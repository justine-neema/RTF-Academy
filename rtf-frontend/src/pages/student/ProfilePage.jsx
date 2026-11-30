import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
import { useProgress } from '../../context/ProgressContext.jsx'

export default function ProfilePage() {
  const { user, updateProfile } = useAuth()
  const { enrollments, certificates } = useProgress()
  
  const [fullName, setFullName] = useState(user?.full_name || '')
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function handleSubmit(e) {
    e.preventDefault()
    setSaving(true)
    setMessage('')
    setError('')
    try {
      await updateProfile({ full_name: fullName })
      setMessage('Profile updated successfully!')
    } catch (err) {
      setError(err.message || 'Failed to update profile.')
    } finally {
      setSaving(false)
    }
  }

  if (!user) return null

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 animate-fade-in">
      
      {/* Header matching Canvas style */}
      <div className="border-b border-gray-200 pb-4 mb-6">
        <h1 className="text-2xl font-bold text-navy">Profile Dashboard</h1>
      </div>

      <div className="space-y-8">
        
        {/* Personal Information Form */}
        <section>
          <h2 className="text-lg font-bold text-navy mb-4">Personal Information</h2>
          
          {message && <div className="bg-green-50 text-green-700 text-sm px-4 py-3 rounded-md mb-4">{message}</div>}
          {error && <div className="bg-red-50 text-red-700 text-sm px-4 py-3 rounded-md mb-4">{error}</div>}

          <form onSubmit={handleSubmit} className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-gold/50 focus:border-gold transition-colors"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email Address (Read-only)</label>
                <input
                  type="email"
                  value={user.email}
                  disabled
                  className="w-full border border-gray-200 bg-gray-50 rounded-lg px-3 py-2 text-sm text-gray-500 cursor-not-allowed"
                />
              </div>
            </div>
            <div className="flex justify-end pt-2 border-t border-gray-100">
              <button 
                type="submit" 
                disabled={saving || fullName === user.full_name}
                className="bg-navy text-white px-6 py-2 rounded-lg text-sm font-medium hover:bg-opacity-90 disabled:opacity-50 transition-all shadow-sm"
              >
                {saving ? 'Saving...' : 'Update Profile'}
              </button>
            </div>
          </form>
        </section>

        {/* Recent Activity (Canvas Style) */}
        <section>
          <h2 className="text-lg font-bold text-navy mb-4">Recent Activity</h2>
          <div className="border border-gray-200 rounded-xl divide-y divide-gray-200 bg-white shadow-sm">
            {enrollments.length === 0 ? (
              <div className="p-8 text-center text-gray-500 text-sm">
                No recent activity. <Link to="/courses" className="text-gold hover:underline font-medium">Enroll in a course</Link> to get started.
              </div>
            ) : (
              enrollments.map((enr) => (
                <div key={enr.id} className="p-4 flex items-start gap-4 hover:bg-gray-50 transition-colors">
                  <div className="w-10 h-10 rounded bg-navy/10 flex items-center justify-center text-navy font-bold flex-shrink-0 mt-1">
                    {enr.course_title?.charAt(0) || 'C'}
                  </div>
                  <div className="flex-1">
                    <div className="flex justify-between items-start mb-1">
                      <h3 className="text-sm font-semibold text-navy hover:underline cursor-pointer">
                        {enr.course_title || (enr.course && enr.course.title)}
                      </h3>
                      <span className="text-xs text-gray-500">
                        {enr.is_completed ? 'Completed' : 'In Progress'}
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-1.5 mt-2 max-w-md">
                      <div 
                        className="bg-gold h-1.5 rounded-full" 
                        style={{ width: `${enr.progress_percentage || 0}%` }}
                      ></div>
                    </div>
                    <p className="text-xs text-gray-500 mt-1">{enr.progress_percentage || 0}% complete</p>
                  </div>
                </div>
              ))
            )}
          </div>
        </section>

        {/* Certificates Section */}
        {certificates.length > 0 && (
          <section>
            <h2 className="text-lg font-bold text-navy mb-4">Certificates Earned</h2>
            <div className="border border-gray-200 rounded-xl divide-y divide-gray-200 bg-white shadow-sm">
              {certificates.map((cert) => (
                <div key={cert.id} className="p-4 flex justify-between items-center">
                  <div>
                    <h3 className="text-sm font-semibold text-navy">{cert.course?.title}</h3>
                    <p className="text-xs text-gray-500">Issued {new Date(cert.issued_at).toLocaleDateString()}</p>
                  </div>
                  <Link to="/certificates" className="text-sm text-gold hover:underline font-medium">
                    View Certificate
                  </Link>
                </div>
              ))}
            </div>
          </section>
        )}

      </div>
    </div>
  )
}