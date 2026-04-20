import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import API from '../api/axios';
import { formatApiError } from '../api/errors';
import PasswordHints, { checkPassword } from '../components/PasswordHints';

export default function Register() {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const pwCheck = checkPassword(password);
  const formValid = username.trim().length >= 3 && email.includes('@') && pwCheck.valid;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    // Pre-validate so the user gets immediate feedback without waiting on a 422 round-trip
    if (!pwCheck.valid) {
      setError('Password does not meet the policy. See requirements below the field.');
      return;
    }

    setLoading(true);
    try {
      await API.post('/auth/register', { username, email, password });
      setSuccess('Account created successfully! Redirecting to login...');
      setTimeout(() => navigate('/'), 2000);
    } catch (err) {
      setError(formatApiError(err, 'Registration failed. Please try again.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      {/* Background decoration */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 right-1/4 w-96 h-96 bg-neon-green/5 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 left-1/4 w-96 h-96 bg-neon-cyan/5 rounded-full blur-3xl" />
      </div>

      <div className="w-full max-w-md relative z-10">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="text-5xl mb-4">⚔️</div>
          <h1 className="text-3xl font-bold text-neon-green text-glow-green mb-2">
            CyberShishya
          </h1>
          <p className="text-gray-500 text-sm font-mono">
            [ Create Your Warrior Account ]
          </p>
        </div>

        {/* Register card */}
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-8 shadow-neon">
          <div className="flex items-center gap-2 mb-6">
            <span className="text-neon-green font-mono text-sm">$</span>
            <h2 className="text-xl font-semibold text-gray-200">Register</h2>
          </div>

          {error && (
            <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm">
              {error}
            </div>
          )}

          {success && (
            <div className="mb-4 p-3 bg-neon-green/10 border border-neon-green/30 rounded text-neon-green text-sm">
              {success}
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
                placeholder="Choose a username"
              />
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1.5 font-mono">email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 placeholder-gray-600 focus:outline-none focus:border-neon-green/50 focus:ring-1 focus:ring-neon-green/30 transition-all"
                placeholder="your@email.com"
              />
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1.5 font-mono">password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={12}
                maxLength={128}
                className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 placeholder-gray-600 focus:outline-none focus:border-neon-green/50 focus:ring-1 focus:ring-neon-green/30 transition-all"
                placeholder="Min 12 chars; mix letters, digits, symbols"
              />
              <PasswordHints password={password} />
            </div>

            <button
              type="submit"
              disabled={loading || !formValid}
              className="w-full py-2.5 bg-neon-green/10 border border-neon-green/40 text-neon-green rounded font-semibold hover:bg-neon-green/20 hover:shadow-neon transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                  </svg>
                  Creating Account...
                </span>
              ) : (
                'Register'
              )}
            </button>
          </form>

          <div className="mt-6 text-center text-sm text-gray-500">
            Already have an account?{' '}
            <Link to="/" className="text-neon-cyan hover:underline">
              Login here
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
