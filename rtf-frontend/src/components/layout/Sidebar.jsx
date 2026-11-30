import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
import logo from '../../assets/logo.png'

export default function Sidebar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  const navClass = ({ isActive }) =>
    `flex items-center gap-3 px-6 py-3 text-sm font-medium transition-colors ${
      isActive
        ? 'bg-white/10 text-gold border-r-4 border-gold'
        : 'text-gray-300 hover:bg-white/5 hover:text-white'
    }`

  return (
    <aside className="w-64 bg-navy text-white flex flex-col h-screen fixed top-0 left-0 z-50 shadow-xl">
      
      {/* RTF Branding */}
      <div className="h-16 flex items-center justify-center px-4 border-b border-white/10 bg-white">
        <img src={logo} alt="RTF Academy" className="h-10 object-contain" />
      </div>

      {/* User Profile Summary (Always visible here, like Canvas) */}
      <div className="flex flex-col items-center pt-6 pb-6 px-4 border-b border-white/10">
        <div className="w-20 h-20 rounded-full bg-gold text-navy-dark flex items-center justify-center text-3xl font-bold mb-3 shadow-lg">
          {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'U'}
        </div>
        <h2 className="text-sm font-bold text-white text-center">{user?.full_name || 'Learner'}</h2>
        <p className="text-xs text-gray-400 mt-1 truncate w-full text-center">{user?.email}</p>
        <button 
          onClick={handleLogout}
          className="mt-4 px-4 py-1.5 text-xs font-semibold bg-red-500/20 text-red-300 rounded hover:bg-red-500 hover:text-white transition-colors"
        >
          Logout
        </button>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 overflow-y-auto py-4">
        <ul className="space-y-1">
          <li>
            <NavLink to="/dashboard" className={navClass}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>
              My Learning
            </NavLink>
          </li>
          <li>
            <NavLink to="/courses" className={navClass}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
              Courses
            </NavLink>
          </li>
          <li>
            <NavLink to="/certificates" className={navClass}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg>
              Certificates
            </NavLink>
          </li>
          <li>
            <NavLink to="/profile" className={navClass}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
              Profile
            </NavLink>
          </li>
        </ul>
      </nav>

      {/* Bottom Area */}
      <div className="p-4 border-t border-white/10 bg-navy-dark">
        <p className="text-[10px] text-gray-400 text-center uppercase tracking-wider font-semibold">
          RTF Academy Portal
        </p>
      </div>
    </aside>
  )
}