import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../App';
import API from '../api/axios';
import { formatApiError } from '../api/errors';

export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // Login to get token
      const res = await API.post('/auth/login', { username, password });
      const token = res.data.access_token;

      // Fetch user info
      const userRes = await API.get('/auth/me', {
        headers: { Authorization: `Bearer ${token}` },
      });

      login(token, userRes.data);
      navigate('/dashboard');
    } catch (err) {
      setError(formatApiError(err, 'Login failed. Check your credentials.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      {/* Background decoration */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-neon-green/5 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-neon-cyan/5 rounded-full blur-3xl" />
      </div>

      <div className="w-full max-w-md relative z-10">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="text-5xl mb-4">⚔️</div>
          <h1 className="text-3xl font-bold text-neon-green text-glow-green mb-2">
            CyberShishya
          </h1>
          <p className="text-gray-500 text-sm font-mono">
            [ AI-Orchestrated Cyber Range ]
          </p>
        </div>

        {/* Login card */}
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-8 shadow-neon">
          <div className="flex items-center gap-2 mb-6">
            <span className="text-neon-green font-mono text-sm">$</span>
            <h2 className="text-xl font-semibold text-gray-200">Login</h2>
          </div>

          {error && (
            <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm text-gray-400 mb-1.5 font-mono">username</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 placeholder-gray-600 focus:outline-none focus:border-neon-green/50 focus:ring-1 focus:ring-neon-green/30 transition-all"
                placeholder="Enter username"
              />
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1.5 font-mono">password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 placeholder-gray-600 focus:outline-none focus:border-neon-green/50 focus:ring-1 focus:ring-neon-green/30 transition-all"
                placeholder="Enter password"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 bg-neon-green/10 border border-neon-green/40 text-neon-green rounded font-semibold hover:bg-neon-green/20 hover:shadow-neon transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  Authenticating...
                </span>
              ) : (
                'Login'
              )}
            </button>
          </form>

          <div className="mt-6 text-center text-sm text-gray-500">
            Don't have an account?{' '}
            <Link to="/register" className="text-neon-cyan hover:underline">
              Register here
            </Link>
          </div>
        </div>

        <div className="mt-6 text-center text-xs text-gray-600 font-mono">
          v1.0.0 // secure_connection_established
        </div>
      </div>
    </div>
  );
}
