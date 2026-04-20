import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../App';

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const navLinks = [
    { to: '/dashboard', label: 'Dashboard', icon: '>' },
    { to: '/assistant', label: 'AI Assistant', icon: '~' },
    { to: '/ctf', label: 'CTF', icon: '>' },
    { to: '/ctf-designer', label: 'CTF Designer', icon: '+' },
    { to: '/paths', label: 'Paths', icon: '>' },
    { to: '/scoreboard', label: 'Scoreboard', icon: '>' },
    { to: '/profile', label: 'Profile', icon: '>' },
  ];

  if (user?.is_admin) {
    navLinks.push({ to: '/admin', label: 'Admin', icon: '#' });
  }

  const isActive = (path) => location.pathname === path;

  return (
    <nav className="bg-cyber-card border-b border-cyber-border sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/dashboard" className="flex items-center gap-2 group">
            <span className="text-2xl">⚔️</span>
            <span className="text-neon-green font-bold text-lg tracking-wide text-glow-green group-hover:brightness-125 transition-all">
              CyberShishya
            </span>
          </Link>

          {/* Desktop links */}
          <div className="hidden md:flex items-center gap-1">
            {navLinks.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                className={`px-4 py-2 rounded text-sm font-medium transition-all duration-200 ${
                  isActive(link.to)
                    ? 'bg-neon-green/10 text-neon-green border border-neon-green/30'
                    : 'text-gray-400 hover:text-neon-green hover:bg-white/5'
                }`}
              >
                <span className="text-neon-green/50 mr-1 font-mono">{link.icon}</span>
                {link.label}
              </Link>
            ))}
          </div>

          {/* User section */}
          <div className="hidden md:flex items-center gap-4">
            <div className="text-sm text-gray-400">
              <span className="text-neon-cyan font-mono">@</span>
              <span className="text-gray-300">{user?.username}</span>
              {user?.is_admin && (
                <span className="ml-2 text-xs bg-red-500/20 text-red-400 px-2 py-0.5 rounded border border-red-500/30">
                  ADMIN
                </span>
              )}
            </div>
            <button
              onClick={handleLogout}
              className="px-3 py-1.5 text-sm text-red-400 border border-red-500/30 rounded hover:bg-red-500/10 hover:text-red-300 transition-all duration-200"
            >
              Logout
            </button>
          </div>

          {/* Mobile hamburger */}
          <button
            onClick={() => setMobileOpen(!mobileOpen)}
            className="md:hidden text-gray-400 hover:text-neon-green transition-colors"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              {mobileOpen ? (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              )}
            </svg>
          </button>
        </div>

        {/* Mobile menu */}
        {mobileOpen && (
          <div className="md:hidden pb-4 border-t border-cyber-border mt-2 pt-3">
            {navLinks.map((link) => (
              <Link
                key={link.to}
                to={link.to}
                onClick={() => setMobileOpen(false)}
                className={`block px-4 py-2 rounded text-sm font-medium mb-1 ${
                  isActive(link.to)
                    ? 'bg-neon-green/10 text-neon-green'
                    : 'text-gray-400 hover:text-neon-green hover:bg-white/5'
                }`}
              >
                {link.label}
              </Link>
            ))}
            <div className="mt-3 px-4 flex items-center justify-between">
              <span className="text-sm text-gray-400">@{user?.username}</span>
              <button
                onClick={handleLogout}
                className="px-3 py-1.5 text-sm text-red-400 border border-red-500/30 rounded hover:bg-red-500/10 transition-all"
              >
                Logout
              </button>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}
