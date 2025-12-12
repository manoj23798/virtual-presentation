import { useState, useEffect } from 'react'
import axios from 'axios'
import Presenter from './components/Presenter'
import Uploader from './components/Uploader'
import Login from './components/Login'
import Signup from './components/Signup'

function App() {
  const [view, setView] = useState('loading')
  const [token, setToken] = useState(localStorage.getItem('token'))
  const [username, setUsername] = useState(localStorage.getItem('username'))
  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

  useEffect(() => {
    if (token) {
      // Verify token or just proceed? Proceeds for now.
      checkState()
    } else {
      setView('login')
    }
  }, [token])

  const checkState = async () => {
    try {
      const res = await axios.get(`${API_URL}/api/current-state`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (res.data.slides && res.data.slides.length > 0) {
        setView('presenter')
      } else {
        setView('uploader')
      }
    } catch (e) {
      console.error("Backend error or auth failed", e)
      if (e.response && e.response.status === 403) {
        handleLogout()
      } else {
        setView('uploader')
      }
    }
  }

  const handleLogin = (newToken, newUsers) => {
    localStorage.setItem('token', newToken)
    localStorage.setItem('username', newUsers)
    setToken(newToken)
    setUsername(newUsers)
    // Effect will trigger checkState
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    setToken(null)
    setUsername(null)
    setView('login')
  }

  return (
    <div className="w-full h-screen bg-gray-900 text-white flex flex-col items-center justify-center font-sans">
      {view !== 'presenter' && (
        <h1 className="absolute top-4 left-4 text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400 z-50">
          AI Presenter
        </h1>
      )}

      {token && (
        <div className="absolute top-4 right-4 z-50 flex items-center gap-4">
          <span className="text-gray-400">Hi, {username}</span>
          <button onClick={handleLogout} className="px-3 py-1 bg-red-900/50 hover:bg-red-800 rounded border border-red-800 text-sm transition">
            Sign Out
          </button>
        </div>
      )}

      {view === 'loading' && (
        <div className="animate-pulse text-xl text-blue-400">Loading...</div>
      )}

      {view === 'login' && <Login apiUrl={API_URL} onLogin={handleLogin} onSwitchToSignup={() => setView('signup')} />}

      {view === 'signup' && <Signup apiUrl={API_URL} onSwitchToLogin={() => setView('login')} />}

      {view === 'uploader' && (
        <Uploader apiUrl={API_URL} token={token} onUploadComplete={() => setView('presenter')} />
      )}

      {view === 'presenter' && (
        <Presenter apiUrl={API_URL} token={token} onBack={() => setView('uploader')} />
      )}
    </div>
  )
}

export default App
