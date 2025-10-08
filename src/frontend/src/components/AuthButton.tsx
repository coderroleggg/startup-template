import { useAuth } from '../contexts/AuthContext'
import { authApi } from '../utils/api'
import { LogIn, LogOut } from 'lucide-react'

// PosterLab design tokens
const TOKENS = {
  paper: "#F6F3EE",
  ink: "#0D0D0D", 
  grid: "#D9D6CF",
  blue: "#1F6FFF",
}

const AuthButton = () => {
  const { user, isAuthenticated, logout, signIn } = useAuth()

  const handleLogin = () => {
    // Store current path for redirect after login
    localStorage.setItem('redirect_after_login', window.location.pathname)
    signIn()
  }

  if (isAuthenticated && user) {
    return (
      <button
        onClick={logout}
        className="flex items-center gap-2 px-4 py-2 text-sm font-medium border rounded-lg transition-colors hover:opacity-90"
        style={{ 
          borderColor: TOKENS.grid,
          background: '#dc3545',
          color: '#ffffff'
        }}
      >
        <LogOut size={16} />
        <span>Sign Out</span>
      </button>
    )
  }

  return (
    <button
      onClick={handleLogin}
      className="flex items-center gap-2 px-4 py-2 text-sm font-medium border rounded-lg transition-colors hover:opacity-90"
      style={{ 
        borderColor: TOKENS.grid,
        background: TOKENS.blue,
        color: '#ffffff'
      }}
    >
      <LogIn size={16} />
      <span>Sign in with Google</span>
    </button>
  )
}

export default AuthButton