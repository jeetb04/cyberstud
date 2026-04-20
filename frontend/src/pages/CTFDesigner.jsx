import React, { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { useAuth } from '../App';
import API from '../api/axios';

const CATEGORIES = [
  { id: 'web',          label: 'Web Security',    icon: '🌐' },
  { id: 'pwn',          label: 'Binary Exploit',  icon: '💥' },
  { id: 'crypto',       label: 'Cryptography',    icon: '🔐' },
  { id: 'forensics',    label: 'Forensics',       icon: '🔍' },
  { id: 'network',      label: 'Network',         icon: '📡' },
  { id: 'recon',        label: 'Recon / OSINT',   icon: '🕵' },
  { id: 'ai-security',  label: 'AI Security',     icon: '🤖' },
  { id: 'misc',         label: 'Miscellaneous',   icon: '🧩' },
];

const SL_CONFIG = {
  1: { name: 'Unprotected',    color: 'text-green-400',  bg: 'bg-green-500/10',  border: 'border-green-500/40',  bar: 'bg-green-500'  },
  2: { name: 'Basic Defenses', color: 'text-cyan-400',   bg: 'bg-cyan-500/10',   border: 'border-cyan-500/40',   bar: 'bg-cyan-500'   },
  3: { name: 'Hardened',       color: 'text-yellow-400', bg: 'bg-yellow-500/10', border: 'border-yellow-500/40', bar: 'bg-yellow-500' },
  4: { name: 'Fortified',      color: 'text-orange-400', bg: 'bg-orange-500/10', border: 'border-orange-500/40', bar: 'bg-orange-500' },
  5: { name: 'Red Team',       color: 'text-red-400',    bg: 'bg-red-500/10',    border: 'border-red-500/40',    bar: 'bg-red-500'    },
};

const difficultyConfig = {
  L1: { label: 'L1 Easy',   color: 'text-green-400',  bg: 'bg-green-500/10',  border: 'border-green-500/30' },
  L2: { label: 'L2 Medium', color: 'text-yellow-400', bg: 'bg-yellow-500/10', border: 'border-yellow-500/30' },
  L3: { label: 'L3 Hard',   color: 'text-red-400',    bg: 'bg-red-500/10',    border: 'border-red-500/30' },
};

export default function CTFDesigner() {
  const { user } = useAuth();
  const [searchParams] = useSearchParams();

  // Form state
  const [category, setCategory] = useState('web');
  const [securityLevel, setSecurityLevel] = useState(1);
  const [topic, setTopic] = useState('');
  const [pathId, setPathId] = useState(searchParams.get('pathId') || '');
  const [securityLevels, setSecurityLevels] = useState([]);
  const [paths, setPaths] = useState([]);

  // Generation state
  const [generating, setGenerating] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  // History
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);

  useEffect(() => {
    fetchSecurityLevels();
    fetchPaths();
    fetchHistory();
  }, []);

  const fetchSecurityLevels = async () => {
    try {
      const res = await API.get('/ctf-designer/security-levels');
      setSecurityLevels(res.data);
    } catch { /* uses static SL_CONFIG as fallback */ }
  };

  const fetchPaths = async () => {
    try {
      const res = await API.get('/learning/paths');
      setPaths(res.data);
    } catch { /* silent */ }
  };

  const fetchHistory = async () => {
    try {
      const res = await API.get('/ctf-designer/my-requests');
      setHistory(res.data);
    } catch { /* silent */ }
  };

  const handleGenerate = async () => {
    setGenerating(true);
    setResult(null);
    setError('');

    try {
      const payload = {
        category,
        security_level: securityLevel,
        topic: topic.trim() || undefined,
        learning_path_id: pathId ? parseInt(pathId) : undefined,
      };
      const res = await API.post('/ctf-designer/request', payload);
      setResult(res.data);
      fetchHistory();
    } catch (err) {
      setError(err.response?.data?.detail || 'Generation failed. Please try again.');
    } finally {
      setGenerating(false);
    }
  };

  const handleAssignPath = async (requestId, lpId) => {
    try {
      await API.post(`/ctf-designer/request/${requestId}/assign-path`, {
        learning_path_id: parseInt(lpId),
      });
      fetchHistory();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to assign path');
    }
  };

  const sl = SL_CONFIG[securityLevel] || SL_CONFIG[1];
  const slInfo = securityLevels.find(s => s.level === securityLevel);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">
          <span className="text-neon-cyan">&#x2699;</span> AI CTF Designer
        </h1>
        <p className="text-gray-500 mt-1 font-mono text-sm">
          // The AI Council designs a personalized challenge calibrated to your chosen security level
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* ── Left Column: Configuration ── */}
        <div className="space-y-6">

          {/* Category Selector */}
          <div className="bg-cyber-card border border-cyber-border rounded-lg p-5">
            <h2 className="text-sm font-mono text-gray-400 mb-3 uppercase tracking-wider">1. Choose Category</h2>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              {CATEGORIES.map(cat => (
                <button
                  key={cat.id}
                  onClick={() => setCategory(cat.id)}
                  className={`p-3 rounded-lg border text-center text-sm font-mono transition-all ${
                    category === cat.id
                      ? 'border-neon-green/60 bg-neon-green/10 text-neon-green'
                      : 'border-cyber-border bg-cyber-darker text-gray-400 hover:border-gray-500'
                  }`}
                >
                  <div className="text-lg mb-1">{cat.icon}</div>
                  <div className="text-xs">{cat.label}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Security Level Selector */}
          <div className="bg-cyber-card border border-cyber-border rounded-lg p-5">
            <h2 className="text-sm font-mono text-gray-400 mb-3 uppercase tracking-wider">2. Security Level</h2>
            <div className="space-y-2">
              {[1, 2, 3, 4, 5].map(level => {
                const cfg = SL_CONFIG[level];
                const info = securityLevels.find(s => s.level === level);
                return (
                  <button
                    key={level}
                    onClick={() => setSecurityLevel(level)}
                    className={`w-full text-left p-3 rounded-lg border transition-all ${
                      securityLevel === level
                        ? `${cfg.border} ${cfg.bg} ${cfg.color}`
                        : 'border-cyber-border bg-cyber-darker text-gray-400 hover:border-gray-500'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <span className={`font-bold font-mono text-sm ${securityLevel === level ? cfg.color : 'text-gray-500'}`}>
                          SL{level}
                        </span>
                        <span className="font-mono text-sm">{cfg.name}</span>
                      </div>
                      {/* Level bar indicator */}
                      <div className="flex gap-0.5">
                        {[1,2,3,4,5].map(i => (
                          <div
                            key={i}
                            className={`w-2 h-3 rounded-sm ${i <= level ? cfg.bar : 'bg-gray-700'}`}
                          />
                        ))}
                      </div>
                    </div>
                    {info && (
                      <p className="text-xs text-gray-500 mt-1 ml-9">{info.description}</p>
                    )}
                    {info && securityLevel === level && (
                      <p className="text-xs mt-1 ml-9 opacity-70">
                        Recommended for: {info.recommended_for}
                      </p>
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Optional: Topic & Path */}
          <div className="bg-cyber-card border border-cyber-border rounded-lg p-5 space-y-4">
            <h2 className="text-sm font-mono text-gray-400 mb-1 uppercase tracking-wider">3. Options (optional)</h2>

            <div>
              <label className="block text-xs text-gray-500 mb-1 font-mono">topic / focus</label>
              <input
                type="text"
                value={topic}
                onChange={e => setTopic(e.target.value)}
                placeholder="e.g., JWT authentication, buffer overflow, DNS exfiltration..."
                className="w-full px-3 py-2 bg-cyber-darker border border-cyber-border rounded text-gray-300 text-sm focus:outline-none focus:border-neon-green/50 transition-all placeholder:text-gray-600"
              />
            </div>

            <div>
              <label className="block text-xs text-gray-500 mb-1 font-mono">add to learning path</label>
              <select
                value={pathId}
                onChange={e => setPathId(e.target.value)}
                className="w-full px-3 py-2 bg-cyber-darker border border-cyber-border rounded text-gray-300 text-sm focus:outline-none focus:border-neon-green/50 transition-all"
              >
                <option value="">None (standalone challenge)</option>
                {paths.map(p => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Generate Button */}
          <button
            onClick={handleGenerate}
            disabled={generating}
            className={`w-full py-3 px-6 rounded-lg font-mono font-bold text-sm transition-all ${
              generating
                ? 'bg-gray-700 text-gray-500 cursor-wait'
                : 'bg-neon-cyan/20 border border-neon-cyan/40 text-neon-cyan hover:bg-neon-cyan/30 hover:shadow-lg hover:shadow-neon-cyan/10'
            }`}
          >
            {generating ? (
              <span className="flex items-center justify-center gap-2">
                <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                AI Council is designing your challenge...
              </span>
            ) : (
              'Generate Challenge'
            )}
          </button>

          {error && (
            <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-3 text-red-400 text-sm font-mono">
              {error}
            </div>
          )}
        </div>

        {/* ── Right Column: Result ── */}
        <div className="space-y-6">

          {/* Result Card */}
          {result && result.challenge ? (
            <div className={`bg-cyber-card border rounded-lg overflow-hidden ${
              result.status === 'completed' ? 'border-neon-green/40' : 'border-yellow-500/40'
            }`}>
              {/* Status Banner */}
              <div className={`px-5 py-2 text-xs font-mono flex items-center justify-between ${
                result.status === 'completed'
                  ? 'bg-neon-green/10 text-neon-green'
                  : result.status === 'rejected'
                    ? 'bg-red-500/10 text-red-400'
                    : 'bg-yellow-500/10 text-yellow-400'
              }`}>
                <span>
                  {result.status === 'completed' ? 'Challenge Published' :
                   result.status === 'rejected' ? 'Rejected by Governor' :
                   'Generation Failed'}
                </span>
                {result.saved_id && (
                  <span className="text-gray-500">ID: #{result.saved_id}</span>
                )}
              </div>

              <div className="p-5 space-y-4">
                {/* Title */}
                <h3 className="text-xl font-bold text-gray-100">
                  {result.challenge.title}
                </h3>

                {/* Badges Row */}
                <div className="flex flex-wrap gap-2">
                  {/* Security Level Badge */}
                  {(() => {
                    const slc = SL_CONFIG[result.challenge.security_level] || SL_CONFIG[1];
                    return (
                      <span className={`px-2 py-0.5 rounded text-xs font-mono ${slc.bg} ${slc.color} border ${slc.border}`}>
                        SL{result.challenge.security_level} {slc.name}
                      </span>
                    );
                  })()}

                  {/* Difficulty Badge */}
                  {(() => {
                    const dc = difficultyConfig[result.challenge.difficulty] || difficultyConfig.L1;
                    return (
                      <span className={`px-2 py-0.5 rounded text-xs font-mono ${dc.bg} ${dc.color} border ${dc.border}`}>
                        {dc.label}
                      </span>
                    );
                  })()}

                  {/* Category Badge */}
                  <span className="px-2 py-0.5 rounded text-xs font-mono bg-gray-700/50 text-gray-300 border border-gray-600">
                    {result.challenge.category}
                  </span>

                  {/* Points Badge */}
                  <span className="px-2 py-0.5 rounded text-xs font-mono bg-neon-green/10 text-neon-green border border-neon-green/30">
                    {result.challenge.points} pts
                  </span>
                </div>

                {/* Description */}
                <div className="text-sm text-gray-300 leading-relaxed whitespace-pre-line">
                  {result.challenge.description}
                </div>

                {/* Defenses */}
                {result.challenge.defenses && result.challenge.defenses.length > 0 && (
                  <div className="bg-cyber-darker rounded-lg p-3 border border-cyber-border">
                    <h4 className="text-xs font-mono text-gray-500 mb-2 uppercase">Defenses in Place</h4>
                    <ul className="space-y-1">
                      {result.challenge.defenses.map((def, i) => (
                        <li key={i} className="text-xs text-gray-400 font-mono flex items-start gap-2">
                          <span className="text-red-400 mt-0.5">&#x25CF;</span>
                          {def}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Pipeline Info */}
                {result.pipeline && Object.keys(result.pipeline).length > 0 && (
                  <div className="bg-cyber-darker rounded-lg p-3 border border-cyber-border">
                    <h4 className="text-xs font-mono text-gray-500 mb-2 uppercase">AI Council Pipeline</h4>
                    <div className="flex flex-wrap gap-3 text-xs font-mono">
                      {Object.entries(result.pipeline).map(([role, model]) => (
                        <div key={role} className="text-gray-400">
                          <span className="text-gray-600">{role}:</span>{' '}
                          <span className="text-neon-cyan">{model}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Governance Reason */}
                {result.governance_reason && (
                  <div className="text-xs font-mono text-gray-500">
                    <span className="text-gray-600">Governor:</span> {result.governance_reason}
                  </div>
                )}

                {/* Learning Path Linked */}
                {result.learning_path_linked && (
                  <div className="text-xs font-mono text-neon-green">
                    Linked to learning path
                  </div>
                )}

                {/* Actions */}
                {result.saved_id && (
                  <div className="flex gap-3 pt-2">
                    <Link
                      to="/ctf"
                      className="px-4 py-2 bg-neon-green/20 border border-neon-green/40 text-neon-green rounded text-sm font-mono hover:bg-neon-green/30 transition-all"
                    >
                      Go to Challenges
                    </Link>
                  </div>
                )}
              </div>
            </div>
          ) : !generating && !result ? (
            /* Empty state */
            <div className="bg-cyber-card border border-cyber-border rounded-lg p-10 text-center">
              <div className="text-4xl mb-3 opacity-30">&#x2699;</div>
              <p className="text-gray-500 font-mono text-sm">
                Select a category and security level, then hit Generate.
              </p>
              <p className="text-gray-600 font-mono text-xs mt-2">
                The AI Council will design, evaluate, and verify a challenge for you.
              </p>
            </div>
          ) : result && result.status !== 'completed' ? (
            /* Error/Rejected state */
            <div className="bg-cyber-card border border-red-500/30 rounded-lg p-5">
              <h3 className="text-red-400 font-mono font-bold mb-2">
                {result.status === 'rejected' ? 'Challenge Rejected' : 'Generation Failed'}
              </h3>
              <p className="text-gray-400 text-sm">{result.error || result.governance_reason}</p>
              {result.verification_reasons && result.verification_reasons.length > 0 && (
                <div className="mt-3">
                  <h4 className="text-xs font-mono text-gray-500 mb-1">Verification Issues:</h4>
                  <ul className="text-xs text-gray-500 font-mono space-y-0.5">
                    {result.verification_reasons.map((r, i) => (
                      <li key={i}>- {r}</li>
                    ))}
                  </ul>
                </div>
              )}
              <p className="text-gray-600 text-xs font-mono mt-3">
                Try adjusting your parameters or topic and generate again.
              </p>
            </div>
          ) : null}

          {/* History Section */}
          <div className="bg-cyber-card border border-cyber-border rounded-lg">
            <button
              onClick={() => setShowHistory(!showHistory)}
              className="w-full px-5 py-3 flex items-center justify-between text-left"
            >
              <h2 className="text-sm font-mono text-gray-400 uppercase tracking-wider">
                My Designed Challenges ({history.length})
              </h2>
              <span className="text-gray-500 text-xs">{showHistory ? '▲' : '▼'}</span>
            </button>

            {showHistory && (
              <div className="px-5 pb-4 space-y-2">
                {history.length === 0 ? (
                  <p className="text-gray-600 text-xs font-mono">No challenges designed yet.</p>
                ) : (
                  history.map(req => {
                    const slc = SL_CONFIG[req.security_level] || SL_CONFIG[1];
                    return (
                      <div
                        key={req.id}
                        className="flex items-center justify-between p-2 bg-cyber-darker rounded border border-cyber-border"
                      >
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <span className={`text-xs font-mono px-1.5 py-0.5 rounded ${slc.bg} ${slc.color}`}>
                              SL{req.security_level}
                            </span>
                            <span className="text-xs font-mono text-gray-400">{req.category}</span>
                            <span className={`text-xs font-mono px-1.5 py-0.5 rounded ${
                              req.status === 'completed' ? 'bg-green-500/10 text-green-400' :
                              req.status === 'rejected' ? 'bg-red-500/10 text-red-400' :
                              req.status === 'generating' ? 'bg-yellow-500/10 text-yellow-400' :
                              'bg-gray-700 text-gray-500'
                            }`}>
                              {req.status}
                            </span>
                          </div>
                          {req.challenge_title && (
                            <p className="text-xs text-gray-300 mt-0.5 truncate">{req.challenge_title}</p>
                          )}
                          {req.topic && (
                            <p className="text-xs text-gray-600 truncate">Topic: {req.topic}</p>
                          )}
                        </div>
                        <div className="flex items-center gap-2 ml-2">
                          {req.status === 'completed' && !req.learning_path_id && (
                            <select
                              className="text-xs bg-cyber-darker border border-cyber-border rounded px-1 py-0.5 text-gray-400"
                              defaultValue=""
                              onChange={e => {
                                if (e.target.value) handleAssignPath(req.id, e.target.value);
                              }}
                            >
                              <option value="">+ Path</option>
                              {paths.map(p => (
                                <option key={p.id} value={p.id}>{p.name}</option>
                              ))}
                            </select>
                          )}
                          <span className="text-xs text-gray-600 font-mono whitespace-nowrap">
                            {new Date(req.created_at).toLocaleDateString()}
                          </span>
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
