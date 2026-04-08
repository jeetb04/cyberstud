import React, { useState, useEffect } from 'react';
import API from '../api/axios';

export default function Admin() {
  const [users, setUsers] = useState([]);
  const [challenges, setChallenges] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('users');

  // Generate challenge form
  const [genCategory, setGenCategory] = useState('web');
  const [genDifficulty, setGenDifficulty] = useState('L1');
  const [generating, setGenerating] = useState(false);
  const [genResult, setGenResult] = useState(null);
  const [genError, setGenError] = useState('');

  // AI Council
  const [councilStatus, setCouncilStatus] = useState(null);
  const [councilLoading, setCouncilLoading] = useState(false);

  // Generate lab
  const [labType, setLabType] = useState('vuln-lab');
  const [labDifficulty, setLabDifficulty] = useState('L1');
  const [generatingLab, setGeneratingLab] = useState(false);
  const [labResult, setLabResult] = useState(null);
  const [labError, setLabError] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [usersRes, challengesRes] = await Promise.all([
        API.get('/admin/users'),
        API.get('/admin/challenges'),
      ]);
      setUsers(usersRes.data);
      setChallenges(challengesRes.data);
    } catch {
      // silent fail
    } finally {
      setLoading(false);
    }
  };

  const generateChallenge = async () => {
    setGenerating(true);
    setGenResult(null);
    setGenError('');
    try {
      const res = await API.post('/admin/generate-challenge', {
        category: genCategory,
        difficulty: genDifficulty,
      });
      setGenResult(res.data);
      fetchData(); // refresh challenges list
    } catch (err) {
      setGenError(err.response?.data?.detail || 'Failed to generate challenge');
    } finally {
      setGenerating(false);
    }
  };

  const generateLab = async () => {
    setGeneratingLab(true);
    setLabResult(null);
    setLabError('');
    try {
      const res = await API.post('/admin/generate-lab', {
        lab_type: labType,
        difficulty: labDifficulty,
      });
      setLabResult(res.data);
    } catch (err) {
      setLabError(err.response?.data?.detail || 'Failed to generate lab config');
    } finally {
      setGeneratingLab(false);
    }
  };

  const fetchCouncilStatus = async () => {
    setCouncilLoading(true);
    try {
      const res = await API.get('/admin/council-status');
      setCouncilStatus(res.data);
    } catch {
      // silent fail
    } finally {
      setCouncilLoading(false);
    }
  };

  const tabs = [
    { id: 'users', label: 'Users' },
    { id: 'challenges', label: 'Challenges' },
    { id: 'generate', label: 'AI Generate' },
    { id: 'council', label: 'AI Council' },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <svg className="animate-spin h-8 w-8 text-neon-green mx-auto mb-3" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          <p className="text-gray-500 font-mono text-sm">Loading admin panel...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">
          <span className="text-red-400">#</span> Admin Panel
        </h1>
        <p className="text-gray-500 mt-1 font-mono text-sm">// System Administration :: Privileged Access</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 border-b border-cyber-border pb-0">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-5 py-2.5 text-sm font-medium rounded-t transition-all ${
              activeTab === tab.id
                ? 'bg-cyber-card text-neon-green border border-cyber-border border-b-cyber-card -mb-px'
                : 'text-gray-500 hover:text-gray-300 hover:bg-white/5'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Users tab */}
      {activeTab === 'users' && (
        <div className="bg-cyber-card border border-cyber-border rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-cyber-border flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-200">All Users</h2>
            <span className="text-xs text-gray-500 font-mono">{users.length} user(s)</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-xs text-gray-500 font-mono uppercase tracking-wider border-b border-cyber-border bg-cyber-surface">
                  <th className="px-6 py-3 text-left">ID</th>
                  <th className="px-6 py-3 text-left">Username</th>
                  <th className="px-6 py-3 text-left">Email</th>
                  <th className="px-6 py-3 text-left">Role</th>
                  <th className="px-6 py-3 text-left">Created</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id} className="border-b border-cyber-border/50 hover:bg-white/[0.02] transition-colors">
                    <td className="px-6 py-3 text-sm text-gray-500 font-mono">{u.id}</td>
                    <td className="px-6 py-3 text-sm text-gray-200 font-medium">{u.username}</td>
                    <td className="px-6 py-3 text-sm text-gray-400">{u.email}</td>
                    <td className="px-6 py-3">
                      {u.is_admin ? (
                        <span className="text-xs bg-red-500/10 text-red-400 px-2 py-0.5 rounded border border-red-500/30">
                          ADMIN
                        </span>
                      ) : (
                        <span className="text-xs bg-gray-500/10 text-gray-400 px-2 py-0.5 rounded border border-gray-500/30">
                          USER
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-3 text-sm text-gray-500 font-mono">
                      {new Date(u.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Challenges tab */}
      {activeTab === 'challenges' && (
        <div className="bg-cyber-card border border-cyber-border rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-cyber-border flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-200">All Challenges (with flags)</h2>
            <span className="text-xs text-gray-500 font-mono">{challenges.length} challenge(s)</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-xs text-gray-500 font-mono uppercase tracking-wider border-b border-cyber-border bg-cyber-surface">
                  <th className="px-6 py-3 text-left">ID</th>
                  <th className="px-6 py-3 text-left">Title</th>
                  <th className="px-6 py-3 text-left">Category</th>
                  <th className="px-6 py-3 text-left">Difficulty</th>
                  <th className="px-6 py-3 text-left">Points</th>
                  <th className="px-6 py-3 text-left">Flag</th>
                  <th className="px-6 py-3 text-left">AI</th>
                </tr>
              </thead>
              <tbody>
                {challenges.map((c) => (
                  <tr key={c.id} className="border-b border-cyber-border/50 hover:bg-white/[0.02] transition-colors">
                    <td className="px-6 py-3 text-sm text-gray-500 font-mono">{c.id}</td>
                    <td className="px-6 py-3 text-sm text-gray-200 font-medium">{c.title}</td>
                    <td className="px-6 py-3 text-sm text-gray-400">{c.category}</td>
                    <td className="px-6 py-3">
                      <span
                        className={`text-xs px-2 py-0.5 rounded border ${
                          c.difficulty === 'L1'
                            ? 'bg-green-500/10 text-green-400 border-green-500/30'
                            : c.difficulty === 'L2'
                            ? 'bg-yellow-500/10 text-yellow-400 border-yellow-500/30'
                            : 'bg-red-500/10 text-red-400 border-red-500/30'
                        }`}
                      >
                        {c.difficulty}
                      </span>
                    </td>
                    <td className="px-6 py-3 text-sm text-neon-cyan font-mono">{c.points}</td>
                    <td className="px-6 py-3 text-sm text-yellow-400 font-mono bg-yellow-500/5">{c.flag}</td>
                    <td className="px-6 py-3 text-sm">
                      {c.is_ai_generated ? (
                        <span className="text-purple-400">Yes</span>
                      ) : (
                        <span className="text-gray-600">No</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Generate tab */}
      {activeTab === 'generate' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Generate Challenge */}
          <div className="bg-cyber-card border border-cyber-border rounded-lg p-6">
            <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
              <span className="text-purple-400 font-mono text-sm">AI</span>
              Generate CTF Challenge
            </h2>

            {genError && (
              <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm">
                {genError}
              </div>
            )}

            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1.5 font-mono">category</label>
                <select
                  value={genCategory}
                  onChange={(e) => setGenCategory(e.target.value)}
                  className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 focus:outline-none focus:border-neon-green/50 transition-all"
                >
                  <option value="web">Web</option>
                  <option value="pwn">Pwn</option>
                  <option value="recon">Recon</option>
                  <option value="crypto">Crypto</option>
                </select>
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-1.5 font-mono">difficulty</label>
                <select
                  value={genDifficulty}
                  onChange={(e) => setGenDifficulty(e.target.value)}
                  className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 focus:outline-none focus:border-neon-green/50 transition-all"
                >
                  <option value="L1">L1 - Easy</option>
                  <option value="L2">L2 - Medium</option>
                  <option value="L3">L3 - Hard</option>
                </select>
              </div>

              <button
                onClick={generateChallenge}
                disabled={generating}
                className="w-full py-2.5 bg-purple-500/10 border border-purple-500/40 text-purple-400 rounded font-semibold hover:bg-purple-500/20 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {generating ? 'AI Council Generating...' : 'Generate Challenge'}
              </button>
            </div>

            {genResult && (
              <div className="mt-4 p-4 bg-cyber-bg border border-purple-500/20 rounded">
                <p className="text-sm text-purple-400 font-mono mb-2">// Generated Challenge</p>
                <p className="text-gray-200 font-medium">{genResult.title}</p>
                <p className="text-sm text-gray-400 mt-1">{genResult.description}</p>
                <div className="flex gap-3 mt-2 text-xs font-mono">
                  <span className="text-neon-cyan">{genResult.points} pts</span>
                  <span className="text-gray-500">{genResult.category}</span>
                  <span className="text-yellow-400">Flag: {genResult.flag}</span>
                </div>
                {genResult.pipeline && (
                  <div className="mt-3 pt-3 border-t border-cyber-border">
                    <p className="text-xs text-gray-500 font-mono mb-1">// Pipeline</p>
                    <p className="text-xs text-gray-400">{typeof genResult.pipeline === 'string' ? genResult.pipeline : JSON.stringify(genResult.pipeline)}</p>
                  </div>
                )}
                {genResult.evaluation_notes && (
                  <div className="mt-2">
                    <p className="text-xs text-gray-500 font-mono mb-1">// Evaluation Notes</p>
                    <p className="text-xs text-gray-400">{genResult.evaluation_notes}</p>
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Generate Lab Config */}
          <div className="bg-cyber-card border border-cyber-border rounded-lg p-6">
            <h2 className="text-lg font-semibold text-gray-200 mb-4 flex items-center gap-2">
              <span className="text-purple-400 font-mono text-sm">AI</span>
              Generate Lab Config
            </h2>

            {labError && (
              <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm">
                {labError}
              </div>
            )}

            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1.5 font-mono">lab_type</label>
                <select
                  value={labType}
                  onChange={(e) => setLabType(e.target.value)}
                  className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 focus:outline-none focus:border-neon-green/50 transition-all"
                >
                  <option value="vuln-lab">Vulnerable Lab</option>
                  <option value="web-app">Web Application</option>
                  <option value="network">Network Lab</option>
                  <option value="forensics">Forensics Lab</option>
                </select>
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-1.5 font-mono">difficulty</label>
                <select
                  value={labDifficulty}
                  onChange={(e) => setLabDifficulty(e.target.value)}
                  className="w-full px-4 py-2.5 bg-cyber-bg border border-cyber-border rounded text-gray-200 focus:outline-none focus:border-neon-green/50 transition-all"
                >
                  <option value="L1">L1 - Easy</option>
                  <option value="L2">L2 - Medium</option>
                  <option value="L3">L3 - Hard</option>
                </select>
              </div>

              <button
                onClick={generateLab}
                disabled={generatingLab}
                className="w-full py-2.5 bg-purple-500/10 border border-purple-500/40 text-purple-400 rounded font-semibold hover:bg-purple-500/20 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {generatingLab ? 'AI Council Generating...' : 'Generate Lab Config'}
              </button>
            </div>

            {labResult && (
              <div className="mt-4 p-4 bg-cyber-bg border border-purple-500/20 rounded">
                <p className="text-sm text-purple-400 font-mono mb-2">// Generated Lab Config</p>
                <p className="text-gray-200 font-medium mb-2">{labResult.message}</p>
                <pre className="text-xs text-gray-400 font-mono overflow-x-auto whitespace-pre-wrap bg-black/30 p-3 rounded border border-cyber-border">
                  {JSON.stringify(labResult.config, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </div>
      )}

      {/* AI Council tab */}
      {activeTab === 'council' && (
        <div>
          {!councilStatus && !councilLoading && (
            <button
              onClick={fetchCouncilStatus}
              className="mb-6 px-5 py-2.5 bg-purple-500/10 border border-purple-500/40 text-purple-400 rounded font-semibold hover:bg-purple-500/20 transition-all"
            >
              Load Council Status
            </button>
          )}
          {councilLoading && (
            <div className="text-center py-8">
              <svg className="animate-spin h-8 w-8 text-neon-green mx-auto mb-3" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              <p className="text-gray-500 font-mono text-sm">Fetching council status...</p>
            </div>
          )}
          {councilStatus && (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
              {(councilStatus.members || councilStatus).map((member, idx) => {
                const statusConfig = {
                  active: { dot: 'bg-green-400', label: 'Active', textColor: 'text-green-400' },
                  mock: { dot: 'bg-yellow-400', label: 'Mock', textColor: 'text-yellow-400' },
                  'rule-based': { dot: 'bg-gray-400', label: 'Rule-based', textColor: 'text-gray-400' },
                };
                const st = statusConfig[member.status] || statusConfig['rule-based'];
                return (
                  <div key={idx} className="bg-cyber-card border border-cyber-border rounded-lg p-5">
                    <div className="flex items-center justify-between mb-3">
                      <h3 className="text-sm font-semibold text-gray-200">{member.role}</h3>
                      <div className="flex items-center gap-1.5">
                        <span className={`w-2 h-2 rounded-full ${st.dot}`}></span>
                        <span className={`text-xs font-mono ${st.textColor}`}>{st.label}</span>
                      </div>
                    </div>
                    <p className="text-xs text-gray-500 font-mono">
                      model: <span className="text-gray-300">{member.model || 'N/A'}</span>
                    </p>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
