import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext.jsx'
import logo from '../../assets/logo.png'

export default function Header() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const isHomePage = location.pathname === '/'

  return (
    <header className="bg-white border-b border-gray-100 fixed top-0 w-full z-50 h-16 flex items-center shadow-sm">
      <div className="max-w-7xl mx-auto px-4 md:px-8 w-full flex items-center justify-between">
        
        <Link to="/" className="flex items-center gap-2">
          <img src={logo} alt="Raise Them Foundation" className="h-10 w-auto object-contain" />
        </Link>

        {isHomePage && (
          <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-navy">
            <Link to="/courses" className="hover:text-blue-600 transition-colors">Browse Courses</Link>
          </nav>
        )}

        <div className="flex items-center gap-4">
          {user ? (
            <Link to="/dashboard" className="text-sm text-white bg-navy px-5 py-2 rounded-md font-medium hover:bg-opacity-90 transition-all">
              Go to Dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="text-sm text-navy font-medium hover:text-blue-600 transition-colors">Sign In</Link>
              <Link to="/register" className="text-sm text-white bg-gold px-5 py-2 rounded-md font-medium hover:bg-opacity-90 transition-all shadow-sm">
                Sign Up
              </Link>
            </>
          )}
        </div>

      </div>
    </header>
  )
}