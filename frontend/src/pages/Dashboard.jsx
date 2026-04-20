import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../App';
import API from '../api/axios';

export default function Dashboard() {
  const { user } = useAuth();
  const [labs, setLabs] = useState([]);
  const [labLoading, setLabLoading] = useState(false);
  const [startingLab, setStartingLab] = useState(false);
  const [labUrl, setLabUrl] = useState('');
  const [labType, setLabType] = useState('vuln-lab');
  const [stats, setStats] = useState({ activeLabs: 0, ctfScore: 0, challengesSolved: 0 });
  const [error, setError] = useState('');
  const [gamification, setGamification] = useState(null);
  const [dailyChallenge, setDailyChallenge] = useState(null);
  const [myPaths, setMyPaths] = useState([]);

  const fetchLabs = async () => {
    try {
      const res = await API.get('/labs/list');
      setLabs(res.data);
      setStats((prev) => ({
        ...prev,
        activeLabs: res.data.filter((l) => l.status === 'running').length,
      }));
    } catch {
      // silent fail
    }
  };

  const fetchScore = async () => {
    try {
      const res = await API.get('/ctf/scoreboard');
      const me = res.data.find((e) => e.user_id === user?.id);
      if (me) {
        setStats((prev) => ({
          ...prev,
          ctfScore: me.total_score,
          challengesSolved: me.challenges_solved,
        }));
      }
    } catch {
      // silent fail
    }
  };

  const fetchGamification = async () => {
    try {
      const res = await API.get('/gamification/profile');
      setGamification(res.data);
    } catch {
      // gamification not available yet
    }
  };

  const fetchDaily = async () => {
    try {
      const res = await API.get('/daily/challenge');
      setDailyChallenge(res.data);
    } catch {
      // daily challenge not available
    }
  };

  const fetchMyPaths = async () => {
    try {
      const res = await API.get('/learning/my-paths');
      setMyPaths(res.data || []);
    } catch {
      // my-paths not available (e.g. fresh user)
    }
  };

  useEffect(() => {
    fetchLabs();
    fetchScore();
    fetchGamification();
    fetchDaily();
    fetchMyPaths();
  }, []);

  const startLab = async () => {
    setStartingLab(true);
    setError('');
    setLabUrl('');
    try {
      const res = await API.post('/labs/start', { lab_type: labType });
      setLabUrl(res.data.lab_url);
      fetchLabs();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start lab');
    } finally {
      setStartingLab(false);
    }
  };

  const stopLab = async (labId) => {
    try {
      await API.post('/labs/stop', { lab_id: labId });
      fetchLabs();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to stop lab');
    }
  };

  const activeLabs = labs.filter((l) => l.status === 'running');

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Welcome */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">
          Welcome back, <span className="text-neon-green text-glow-green">{user?.username}</span>
        </h1>
        <p className="text-gray-500 mt-1 font-mono text-sm">// Dashboard :: System Overview</p>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 hover:border-neon-green/30 transition-all">
          <p className="text-gray-500 text-xs font-mono">active_labs</p>
          <p className="text-3xl font-bold text-neon-green mt-1">{stats.activeLabs}</p>
        </div>
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 hover:border-neon-cyan/30 transition-all">
          <p className="text-gray-500 text-xs font-mono">ctf_score</p>
          <p className="text-3xl font-bold text-neon-cyan mt-1">{stats.ctfScore}</p>
        </div>
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 hover:border-yellow-500/30 transition-all">
          <p className="text-gray-500 text-xs font-mono">solved</p>
          <p className="text-3xl font-bold text-yellow-400 mt-1">{stats.challengesSolved}</p>
        </div>
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 hover:border-purple-500/30 transition-all">
          <p className="text-gray-500 text-xs font-mono">total_xp</p>
          <p className="text-3xl font-bold text-purple-400 mt-1">{gamification?.xp ?? 0}</p>
        </div>
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 hover:border-orange-500/30 transition-all">
          <p className="text-gray-500 text-xs font-mono">rank</p>
          <p className="text-lg font-bold text-orange-400 mt-1 truncate">{gamification?.rank ?? 'Script Kiddie'}</p>
        </div>
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 hover:border-red-500/30 transition-all">
          <p className="text-gray-500 text-xs font-mono">streak</p>
          <p className="text-3xl font-bold text-red-400 mt-1">{gamification?.streak_days ?? 0}<span className="text-lg ml-1">d</span></p>
        </div>
      </div>

      {/* Continue Learning — in-progress paths */}
      {myPaths.filter((p) => !p.completed_at && p.current_challenge_id).length > 0 && (
        <div className="bg-cyber-card border border-purple-500/30 rounded-lg p-6 mb-8">
          <h2 className="text-lg font-semibold text-purple-300 flex items-center gap-2 mb-4">
            <span className="text-2xl">📚</span> Continue Learning
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {myPaths
              .filter((p) => !p.completed_at && p.current_challenge_id)
              .slice(0, 4)
              .map((p) => {
                const pct = p.total_challenges > 0
                  ? Math.round((p.solved_count / p.total_challenges) * 100)
                  : 0;
                return (
                  <Link
                    key={p.path_id}
                    to={`/ctf?fromPath=${p.path_id}&challengeId=${p.current_challenge_id}`}
                    className="block p-4 bg-cyber-bg border border-cyber-border rounded hover:border-purple-500/40 hover:bg-purple-500/5 transition-all group"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="text-gray-200 font-bold group-hover:text-purple-300 transition-colors">
                        {p.path_name}
                      </h3>
                      <span className="text-xs text-gray-500 font-mono">
                        {p.solved_count}/{p.total_challenges}
                      </span>
                    </div>
                    <div className="w-full bg-gray-800 rounded-full h-1.5 mb-2">
                      <div
                        className="bg-purple-400 h-1.5 rounded-full transition-all"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <p className="text-xs text-gray-400 truncate">
                      Next: <span className="text-neon-cyan">{p.current_challenge_title}</span>
                    </p>
                  </Link>
                );
              })}
          </div>
        </div>
      )}

      {/* Daily Challenge */}
      {dailyChallenge && (
        <div className="bg-gradient-to-r from-cyber-card to-purple-900/20 border border-purple-500/30 rounded-lg p-6 mb-8">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-lg font-semibold text-purple-300 flex items-center gap-2">
              <span className="text-2xl">🎯</span> Challenge of the Day
            </h2>
            <span className="text-xs font-mono text-gray-500">{dailyChallenge.date}</span>
          </div>
          <h3 className="text-gray-200 font-bold text-lg">{dailyChallenge.title}</h3>
          <p className="text-gray-400 text-sm mt-1 line-clamp-2">{dailyChallenge.description}</p>
          <div className="flex items-center gap-3 mt-3">
            <span className={`text-xs px-2 py-0.5 rounded border ${
              dailyChallenge.difficulty === 'L1' ? 'text-green-400 border-green-500/30' :
              dailyChallenge.difficulty === 'L2' ? 'text-yellow-400 border-yellow-500/30' :
              'text-red-400 border-red-500/30'
            }`}>{dailyChallenge.difficulty}</span>
            <span className="text-xs text-neon-cyan font-mono">{dailyChallenge.points} pts</span>
            <span className="text-xs text-gray-500">{dailyChallenge.category}</span>
            {dailyChallenge.cve_id && <span className="text-xs text-red-400 font-mono">{dailyChallenge.cve_id}</span>}
          </div>
          <Link to="/ctf" className="inline-block mt-4 px-4 py-2 text-sm bg-purple-500/20 border border-purple-500/40 text-purple-300 rounded hover:bg-purple-500/30 transition-all">
            Attempt Challenge →
          </Link>
        </div>
      )}

      {/* Lab Controls + Quick Links */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Start Lab */}
        <div className="lg:col-span-2 bg-cyber-card border border-cyber-border rounded-lg p-6">
          <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
            <span className="text-neon-green font-mono text-sm">$</span>
            Lab Environment
          </h2>

          {error && (
            <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm">
              {error}
            </div>
          )}

          {labUrl && (
            <div className="mb-4 p-3 bg-neon-green/10 border border-neon-green/30 rounded text-neon-green text-sm font-mono">
              Lab started! Access URL:{' '}
              <a href={labUrl} target="_blank" rel="noreferrer" className="underline hover:brightness-125">
                {labUrl}
              </a>
            </div>
          )}

          <div className="flex flex-wrap gap-3 items-end">
            <div>
              <label className="block text-sm text-gray-400 mb-1.5 font-mono">lab_type</label>
              <select
                value={labType}
                onChange={(e) => setLabType(e.target.value)}
                className="px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 focus:outline-none focus:border-neon-green/50 transition-all"
              >
                <option value="vuln-lab">Vulnerable Lab</option>
                <option value="web-app">Web Application</option>
                <option value="network">Network Lab</option>
                <option value="forensics">Forensics Lab</option>
              </select>
            </div>

            <button
              onClick={startLab}
              disabled={startingLab}
              className="px-6 py-2.5 bg-neon-green/10 border border-neon-green/40 text-neon-green rounded font-semibold hover:bg-neon-green/20 hover:shadow-neon transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {startingLab ? 'Starting...' : 'Start Lab'}
            </button>
          </div>
        </div>

        {/* Quick Links */}
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-6">
          <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
            <span className="text-neon-cyan font-mono text-sm">&gt;</span>
            Quick Links
          </h2>
          <div className="space-y-3">
            <Link
              to="/ctf"
              className="block p-3 bg-cyber-bg border border-cyber-border rounded hover:border-neon-green/30 hover:bg-neon-green/5 transition-all group"
            >
              <span className="text-neon-green group-hover:text-glow-green">🚩 CTF Challenges</span>
              <p className="text-xs text-gray-500 mt-1">Solve challenges, capture flags</p>
            </Link>
            <Link
              to="/paths"
              className="block p-3 bg-cyber-bg border border-cyber-border rounded hover:border-purple-500/30 hover:bg-purple-500/5 transition-all group"
            >
              <span className="text-purple-400">📚 Learning Paths</span>
              <p className="text-xs text-gray-500 mt-1">Structured learning journeys</p>
            </Link>
            <Link
              to="/profile"
              className="block p-3 bg-cyber-bg border border-cyber-border rounded hover:border-orange-500/30 hover:bg-orange-500/5 transition-all group"
            >
              <span className="text-orange-400">👤 Your Profile</span>
              <p className="text-xs text-gray-500 mt-1">XP, badges, skill radar</p>
            </Link>
            <Link
              to="/scoreboard"
              className="block p-3 bg-cyber-bg border border-cyber-border rounded hover:border-neon-cyan/30 hover:bg-neon-cyan/5 transition-all group"
            >
              <span className="text-neon-cyan">🏆 Scoreboard</span>
              <p className="text-xs text-gray-500 mt-1">View rankings and scores</p>
            </Link>
          </div>
        </div>
      </div>

      {/* Active Labs */}
      <div className="bg-cyber-card border border-cyber-border rounded-lg p-6">
        <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
          <span className="text-neon-green font-mono text-sm">#</span>
          Active Labs
          <span className="text-xs bg-neon-green/10 text-neon-green px-2 py-0.5 rounded-full ml-2">
            {activeLabs.length}
          </span>
        </h2>

        {activeLabs.length === 0 ? (
          <p className="text-gray-500 text-sm font-mono py-4 text-center">
            // No active labs. Start one above.
          </p>
        ) : (
          <div className="space-y-3">
            {activeLabs.map((lab) => (
              <div
                key={lab.id}
                className="flex items-center justify-between p-4 bg-cyber-bg border border-cyber-border rounded hover:border-neon-green/20 transition-all"
              >
                <div>
                  <div className="flex items-center gap-3">
                    <span className="w-2 h-2 rounded-full bg-neon-green animate-pulse" />
                    <span className="text-gray-200 font-medium">{lab.lab_type}</span>
                    <span className="text-xs text-gray-500 font-mono">ID: {lab.id}</span>
                  </div>
                  {lab.port && (
                    <p className="text-sm text-gray-500 mt-1 font-mono ml-5">
                      Port: {lab.port} |{' '}
                      <a
                        href={`http://localhost:${lab.port}`}
                        target="_blank"
                        rel="noreferrer"
                        className="text-neon-cyan hover:underline"
                      >
                        Open
                      </a>
                    </p>
                  )}
                </div>
                <button
                  onClick={() => stopLab(lab.id)}
                  className="px-4 py-1.5 text-sm text-red-400 border border-red-500/30 rounded hover:bg-red-500/10 transition-all"
                >
                  Stop
                </button>
              </div>
            ))}
          </div>
        )}

        {/* Stopped labs summary */}
        {labs.filter((l) => l.status === 'stopped').length > 0 && (
          <div className="mt-4 pt-4 border-t border-cyber-border">
            <p className="text-xs text-gray-600 font-mono">
              {labs.filter((l) => l.status === 'stopped').length} stopped lab(s) in history
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
