import { useAuth } from '../../context/AuthContext.jsx'
import Header from './Header'
import Sidebar from './Sidebar'
import Footer from './Footer'

export default function Layout({ children }) {
  const { user } = useAuth()

  // 1. DASHBOARD LAYOUT (Logged in) - Sidebar on left, no top header, no footer
  if (user) {
    return (
      <div className="min-h-screen bg-gray-50 flex">
        <Sidebar />
        {/* ml-64 pushes content to the right of the 64-width sidebar */}
        <main className="ml-64 flex-1 h-screen overflow-y-auto">
          {children}
        </main>
      </div>
    )
  }

  // 2. PUBLIC LAYOUT (Not logged in) - Top Header + Content + Footer
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <Header />
      <main className="flex-1 pt-16">
        {children}
      </main>
      <Footer />
    </div>
  )
}