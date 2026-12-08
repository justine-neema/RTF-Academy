"""
Django settings for config project.
"""
from pathlib import Path
import os
import sys
import dj_database_url
from dotenv import load_dotenv
from datetime import timedelta
from django.core.exceptions import ImproperlyConfigured

# Load .env variables
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ==============================================================================
# 1. CORE SETTINGS
# ==============================================================================
SECRET_KEY = os.getenv('SECRET_KEY')
DEBUG = os.getenv('DEBUG', 'False').lower() in ('1', 'true', 'yes')

if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = 'django-insecure-fallback-key-for-dev'
    else:
        raise ImproperlyConfigured(
            'SECRET_KEY must be set when DEBUG=False or in production.'
        )

# Allow comma-separated hosts from env (e.g., "localhost,rtf-backend.onrender.com")
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# ==============================================================================
# 2. APPLICATIONS
# ==============================================================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'whitenoise.runserver_nostatic', # Required for WhiteNoise in development
    
    # Third-party apps
    'rest_framework',
    'corsheaders',
    
    # Authentication & OAuth
    'dj_rest_auth',
    'dj_rest_auth.registration',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    
    # RTF Academy Core Apps
    'apps.users',
    'apps.courses',
    'apps.progress',
    'apps.quizzes',
    'apps.certificates',
]

# ==============================================================================
# 3. MIDDLEWARE
# ==============================================================================
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware', 
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware', # <-- Only listed once now
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ==============================================================================
# 4. DATABASE (NEON POSTGRESQL)
# ==============================================================================
# When using Neon's connection pooler on Render/Railway, conn_max_age is best set to 0
DATABASES = {
    'default': (
        dj_database_url.config(
            default=os.getenv('DATABASE_URL'),
            conn_max_age=int(os.getenv('DB_CONN_MAX_AGE', 0)),
            conn_health_checks=True,
        )
        if 'test' not in sys.argv
        else {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': ':memory:',
        }
    )
}

# ==============================================================================
# 5. AUTHENTICATION, OAUTH & JWT
# ==============================================================================
AUTH_USER_MODEL = 'users.UserProfile'

SITE_ID = 1

AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

# --- allauth Settings ---
ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*', 'password1*', 'password2*']
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_EMAIL_VERIFICATION = 'none' 

# --- Django REST Framework Configuration ---
REST_FRAMEWORK = {
    'EXCEPTION_HANDLER': 'config.exceptions.rtf_academy_exception_handler',
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}

# --- SimpleJWT Settings ---
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# --- dj-rest-auth Settings ---
REST_AUTH = {
    'USE_JWT': True,
    'JWT_AUTH_COOKIE': 'rtf-auth', 
    'JWT_AUTH_REFRESH_COOKIE': 'rtf-refresh-token',
    'USER_DETAILS_SERIALIZER': 'apps.users.serializers.UserProfileSerializer',
    'TOKEN_MODEL': None,
}

# --- Google OAuth Configuration ---
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
        'OAUTH_PKCE_ENABLED': True,
        'APP': {
            'client_id': os.getenv('GOOGLE_CLIENT_ID', ''),
            'secret': os.getenv('GOOGLE_CLIENT_SECRET', ''),
            'key': ''
        }
    }
}

# --- Password Validation ---
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ==============================================================================
# 6. CORS & CSRF (FRONTEND INTEGRATION)
# ==============================================================================
# Use env var for production (e.g., "https://rtf-frontend.vercel.app,http://localhost:5173")
CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:5173,http://127.0.0.1:5173').split(',')
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

CORS_ALLOW_HEADERS = [
    "accept", "accept-encoding", "authorization", "content-type", "dnt",
    "origin", "user-agent", "x-csrftoken", "x-requested-with",
]

# ==============================================================================
# 7. STATIC FILES & OTHER
# ==============================================================================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Security Headers for Proxy (Render/Railway)
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
# SECURE_SSL_REDIRECT = True # Uncomment this if you want to force HTTPS
# SESSION_COOKIE_SECURE = True # Uncomment if using session auth
# CSRF_COOKIE_SECURE = True # Uncomment if using session auth

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': 'WARNING'},
    'loggers': {
        'django': {'handlers': ['console'], 'level': 'INFO', 'propagate': False},
        'core': {'handlers': ['console'], 'level': 'ERROR', 'propagate': False},
    },
}

# ==============================================================================
# 8. CACHING (REDIS)
# ==============================================================================
# Use env var for production (Render/Railway provide a Redis URL automatically)
REDIS_URL = os.getenv('REDIS_URL', 'redis://127.0.0.1:6379/1')

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": REDIS_URL,
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True, 
            # If your production Redis requires SSL (rediss://), you may need this:
            "SSL_CERT_REQS": None if REDIS_URL.startswith('rediss://') else None,
        },
        "KEY_PREFIX": "rtf"
    }
}