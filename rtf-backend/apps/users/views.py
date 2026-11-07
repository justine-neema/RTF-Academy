from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
import jwt

from .models import UserProfile
from .serializers import UserProfileSerializer, RegisterSerializer

# ==========================================
# 1. STANDARD AUTH (EMAIL & PASSWORD)
# ==========================================

class RegisterView(generics.CreateAPIView):
    queryset = UserProfile.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Inject user data directly into the JWT response, requiring zero extra DB queries."""
    def validate(self, attrs):
        data = super().validate(attrs)
        # self.user is already loaded by SimpleJWT
        data['user'] = UserProfileSerializer(self.user).data
        return data

class CustomLoginView(TokenObtainPairView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CustomTokenObtainPairSerializer

class CurrentUserView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

# ==========================================
# 2. GOOGLE OAUTH (MANUAL IMPLEMENTATION)
# ==========================================

class GoogleLogin(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        token = request.data.get('access_token')
        if not token:
            return Response({"error": "No token provided"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            decoded_token = jwt.decode(token, options={"verify_signature": False}, algorithms=["RS256"])
            email = decoded_token.get('email')
            full_name = decoded_token.get('name', email.split('@')[0] if email else 'Learner')

            if not email:
                return Response({"error": "No email found in token"}, status=status.HTTP_400_BAD_REQUEST)

            user, created = UserProfile.objects.get_or_create(
                email=email,
                defaults={'full_name': full_name, 'role': 'Student', 'is_active': True}
            )

            if not created and not user.full_name:
                user.full_name = full_name
                user.save()

            from rest_framework_simplejwt.tokens import RefreshToken
            refresh = RefreshToken.for_user(user)

            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserProfileSerializer(user).data
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)