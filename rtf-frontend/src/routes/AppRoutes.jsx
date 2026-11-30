import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

import Layout from '../components/layout/Layout.jsx'
import ProtectedRoute from '../components/layout/ProtectedRoute.jsx'

// Public pages
import HomePage              from '../pages/HomePage.jsx'
import LoginPage             from '../pages/auth/LoginPage.jsx'
import RegisterPage          from '../pages/auth/RegisterPage.jsx'
import ForgotPasswordPage    from '../pages/auth/ForgotPasswordPage.jsx'
import CertificateVerifyPage from '../pages/CertificateVerifyPage.jsx'

// Student pages
import CourseCatalogPage     from '../pages/student/CourseCatalogPage.jsx'
import CourseDetailPage      from '../pages/student/CourseDetailPage.jsx'
import StudentDashboard      from '../pages/student/StudentDashboard.jsx'
import CoursePage            from '../pages/student/CoursePage.jsx'
import AssessmentPage        from '../pages/student/AssessmentPage.jsx'
import CertificatesPage      from '../pages/student/CertificatesPage.jsx'
import CourseCompletePage    from '../pages/student/CourseCompletePage.jsx'
import EnrollmentSuccessPage from '../pages/student/EnrollmentSuccessPage.jsx'
import ProfilePage           from '../pages/student/ProfilePage.jsx'

// Admin pages
import AdminDashboard        from '../pages/admin/AdminDashboard.jsx'
import AdminCourseBuilder    from '../pages/admin/AdminCourseBuilder.jsx'
import AdminQuizzesPage      from '../pages/admin/AdminQuizzesPage.jsx'
import AdminQuizEditor       from '../pages/admin/AdminQuizEditor.jsx'

export default function AppRoutes() {
  const { loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-gray-400 text-sm">Loading…</p>
      </div>
    )
  }

  return (
    <Layout>
      <Routes>
        {/* ── Public ─────────────────────────────────────────────────── */}
        {/* Footer is handled globally in Layout for public pages */}
        <Route path="/" element={<HomePage />} />

        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/courses" element={<CourseCatalogPage />} />
        <Route path="/courses/:id" element={<CourseDetailPage />} />

        <Route path="/verify/:code" element={<CertificateVerifyPage />} />

        {/* ── Student (login required) ────────────────────────────────── */}
        <Route path="/dashboard" element={
          <ProtectedRoute><StudentDashboard /></ProtectedRoute>
        } />
        <Route path="/profile" element={
          <ProtectedRoute><ProfilePage /></ProtectedRoute>
        } />
        <Route path="/learn/:id" element={
          <ProtectedRoute><CoursePage /></ProtectedRoute>
        } />
        <Route path="/learn/:id/assessment/:moduleId" element={
          <ProtectedRoute><AssessmentPage /></ProtectedRoute>
        } />
        <Route path="/certificates" element={
          <ProtectedRoute><CertificatesPage /></ProtectedRoute>
        } />
        <Route path="/course-complete/:id" element={
          <ProtectedRoute><CourseCompletePage /></ProtectedRoute>
        } />
        <Route path="/enrollment-success/:id" element={
          <ProtectedRoute><EnrollmentSuccessPage /></ProtectedRoute>
        } />

        {/* ── Admin ───────────────────────────────────────────────────── */}
        <Route path="/admin" element={
          <ProtectedRoute adminOnly><AdminDashboard /></ProtectedRoute>
        } />
        <Route path="/admin/courses" element={
          <ProtectedRoute adminOnly><AdminCourseBuilder /></ProtectedRoute>
        } />
        <Route path="/admin/quizzes" element={
          <ProtectedRoute adminOnly><AdminQuizzesPage /></ProtectedRoute>
        } />
        <Route path="/admin/quizzes/module/:moduleId" element={
          <ProtectedRoute adminOnly><AdminQuizEditor /></ProtectedRoute>
        } />

        {/* ── Fallback ────────────────────────────────────────────────── */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  )
}