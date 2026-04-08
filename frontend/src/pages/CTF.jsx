import React, { useState, useEffect } from 'react';
import { useAuth } from '../App';
import API from '../api/axios';

const difficultyConfig = {
  L1: { label: 'L1 Easy', color: 'text-green-400', bg: 'bg-green-500/10', border: 'border-green-500/30' },
  L2: { label: 'L2 Medium', color: 'text-yellow-400', bg: 'bg-yellow-500/10', border: 'border-yellow-500/30' },
  L3: { label: 'L3 Hard', color: 'text-red-400', bg: 'bg-red-500/10', border: 'border-red-500/30' },
};

export default function CTF() {
  const { user } = useAuth();
  const [challenges, setChallenges] = useState([]);
  const [loading, setLoading] = useState(true);
  const [flags, setFlags] = useState({});
  const [results, setResults] = useState({});
  const [submitting, setSubmitting] = useState({});
  const [solvedSet, setSolvedSet] = useState(new Set());
  const [filterCategory, setFilterCategory] = useState('all');
  const [filterDifficulty, setFilterDifficulty] = useState('all');
  const [hints, setHints] = useState({});
  const [hintLoading, setHintLoading] = useState({});

  useEffect(() => {
    fetchChallenges();
  }, []);

  const fetchChallenges = async () => {
    setLoading(true);
    try {
      const res = await API.get('/ctf/list');
      setChallenges(res.data);
    } catch {
      // silent fail
    } finally {
      setLoading(false);
    }
  };

  const handleFlagChange = (id, value) => {
    setFlags((prev) => ({ ...prev, [id]: value }));
  };

  const submitFlag = async (challengeId) => {
    const flag = flags[challengeId]?.trim();
    if (!flag) return;

    setSubmitting((prev) => ({ ...prev, [challengeId]: true }));
    setResults((prev) => ({ ...prev, [challengeId]: null }));

    try {
      const res = await API.post('/ctf/submit-flag', {
        challenge_id: challengeId,
        flag,
      });
      setResults((prev) => ({ ...prev, [challengeId]: res.data }));
      if (res.data.correct) {
        setSolvedSet((prev) => new Set([...prev, challengeId]));
        setFlags((prev) => ({ ...prev, [challengeId]: '' }));
      }
    } catch (err) {
      setResults((prev) => ({
        ...prev,
        [challengeId]: {
          correct: false,
          message: err.response?.data?.detail || 'Submission failed',
          points_awarded: 0,
        },
      }));
    } finally {
      setSubmitting((prev) => ({ ...prev, [challengeId]: false }));
    }
  };

  const requestHint = async (challengeId, level) => {
    setHintLoading(prev => ({...prev, [`${challengeId}-${level}`]: true}));
    try {
      const res = await API.post('/hints/request', { challenge_id: challengeId, hint_level: level });
      setHints(prev => ({
        ...prev,
        [challengeId]: [...(prev[challengeId] || []), { level, text: res.data.hint_text, cost: res.data.points_deducted }]
      }));
    } catch (err) {
      // show error
    } finally {
      setHintLoading(prev => ({...prev, [`${challengeId}-${level}`]: false}));
    }
  };

  const categories = ['all', ...new Set(challenges.map((c) => c.category))];

  const filtered = challenges.filter((c) => {
    if (filterCategory !== 'all' && c.category !== filterCategory) return false;
    if (filterDifficulty !== 'all' && c.difficulty !== filterDifficulty) return false;
    return true;
  });

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <svg className="animate-spin h-8 w-8 text-neon-green mx-auto mb-3" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          <p className="text-gray-500 font-mono text-sm">Loading challenges...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">
          <span className="text-neon-green">🚩</span> CTF Challenges
        </h1>
        <p className="text-gray-500 mt-1 font-mono text-sm">// Capture The Flag :: Prove Your Skills</p>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3 mb-6">
        <div>
          <label className="block text-xs text-gray-500 mb-1 font-mono">category</label>
          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className="px-3 py-2 bg-cyber-card border border-cyber-border rounded text-gray-300 text-sm focus:outline-none focus:border-neon-green/50 transition-all"
          >
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat === 'all' ? 'All Categories' : cat.charAt(0).toUpperCase() + cat.slice(1)}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs text-gray-500 mb-1 font-mono">difficulty</label>
          <select
            value={filterDifficulty}
            onChange={(e) => setFilterDifficulty(e.target.value)}
            className="px-3 py-2 bg-cyber-card border border-cyber-border rounded text-gray-300 text-sm focus:outline-none focus:border-neon-green/50 transition-all"
          >
            <option value="all">All Levels</option>
            <option value="L1">L1 - Easy</option>
            <option value="L2">L2 - Medium</option>
            <option value="L3">L3 - Hard</option>
          </select>
        </div>
        <div className="flex items-end">
          <span className="text-xs text-gray-600 font-mono pb-2">
            {filtered.length} challenge{filtered.length !== 1 ? 's' : ''} found
          </span>
        </div>
      </div>

      {/* Challenge cards */}
      {filtered.length === 0 ? (
        <div className="text-center py-16">
          <p className="text-gray-500 font-mono">// No challenges found matching filters</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {filtered.map((challenge) => {
            const diff = difficultyConfig[challenge.difficulty] || difficultyConfig.L1;
            const solved = solvedSet.has(challenge.id);
            const result = results[challenge.id];

            return (
              <div
                key={challenge.id}
                className={`bg-cyber-card border rounded-lg p-6 transition-all hover:shadow-lg ${
                  solved ? 'border-neon-green/40 bg-neon-green/5' : 'border-cyber-border hover:border-gray-700'
                }`}
              >
                {/* Header */}
                <div className="flex items-start justify-between mb-3">
                  <h3 className="text-lg font-semibold text-gray-200 flex-1 pr-2">
                    {solved && <span className="text-neon-green mr-1">✓</span>}
                    {challenge.title}
                  </h3>
                  <span className={`text-xs px-2 py-1 rounded ${diff.bg} ${diff.color} ${diff.border} border whitespace-nowrap`}>
                    {diff.label}
                  </span>
                </div>

                {/* Meta */}
                <div className="flex items-center gap-3 mb-3">
                  <span className="text-xs text-gray-500 font-mono bg-cyber-bg px-2 py-0.5 rounded">
                    {challenge.category}
                  </span>
                  <span className="text-xs text-neon-cyan font-mono">
                    {challenge.points} pts
                  </span>
                  {challenge.is_ai_generated && (
                    <span className="text-xs text-purple-400 font-mono bg-purple-500/10 px-2 py-0.5 rounded border border-purple-500/20">
                      AI
                    </span>
                  )}
                </div>

                {/* Description */}
                <p className="text-sm text-gray-400 mb-3 leading-relaxed">
                  {challenge.description}
                </p>

                {/* MITRE/OWASP Tags */}
                {(challenge.mitre_attack_id || challenge.owasp_category) && (
                  <div className="flex flex-wrap gap-1.5 mb-3">
                    {challenge.mitre_attack_id && (
                      <span className="text-xs text-orange-400 bg-orange-500/10 px-2 py-0.5 rounded border border-orange-500/20 font-mono">
                        {challenge.mitre_attack_id}
                      </span>
                    )}
                    {challenge.owasp_category && (
                      <span className="text-xs text-blue-400 bg-blue-500/10 px-2 py-0.5 rounded border border-blue-500/20 font-mono">
                        {challenge.owasp_category}
                      </span>
                    )}
                  </div>
                )}

                {/* Hints */}
                {!solved && (
                  <div className="mb-3">
                    <p className="text-xs text-gray-500 font-mono mb-1.5">hints:</p>
                    <div className="flex gap-2 mb-2">
                      {[
                        { level: 1, cost: 10 },
                        { level: 2, cost: 25 },
                        { level: 3, cost: 50 },
                      ].map(({ level, cost }) => {
                        const alreadyUnlocked = (hints[challenge.id] || []).some(h => h.level === level);
                        return (
                          <button
                            key={level}
                            onClick={() => requestHint(challenge.id, level)}
                            disabled={alreadyUnlocked || hintLoading[`${challenge.id}-${level}`]}
                            className={`px-2.5 py-1 text-xs rounded border transition-all ${
                              alreadyUnlocked
                                ? 'bg-neon-cyan/10 border-neon-cyan/30 text-neon-cyan cursor-default'
                                : 'bg-yellow-500/10 border-yellow-500/30 text-yellow-400 hover:bg-yellow-500/20 disabled:opacity-50'
                            }`}
                          >
                            {hintLoading[`${challenge.id}-${level}`] ? '...' : `L${level} (-${cost} XP)`}
                          </button>
                        );
                      })}
                    </div>
                    {(hints[challenge.id] || []).map((h, idx) => (
                      <div key={idx} className="text-xs text-gray-300 bg-cyber-bg border border-cyber-border rounded p-2 mb-1">
                        <span className="text-neon-cyan font-mono mr-1">L{h.level}:</span>
                        {h.text}
                        <span className="text-gray-600 ml-1">(-{h.cost} XP)</span>
                      </div>
                    ))}
                  </div>
                )}

                {/* Result message */}
                {result && (
                  <div
                    className={`mb-3 p-2.5 rounded text-sm ${
                      result.correct
                        ? 'bg-neon-green/10 border border-neon-green/30 text-neon-green'
                        : 'bg-red-500/10 border border-red-500/30 text-red-400'
                    }`}
                  >
                    {result.message}
                    {result.correct && result.badges_earned && result.badges_earned.length > 0 && (
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {result.badges_earned.map((badge, idx) => (
                          <span key={idx} className="inline-flex items-center gap-1 text-xs bg-yellow-500/10 text-yellow-400 px-2 py-0.5 rounded border border-yellow-500/30">
                            {badge.icon || '🏆'} {badge.name || badge}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Flag submission */}
                {solved ? (
                  <div className="flex items-center gap-2 text-sm text-neon-green font-mono">
                    <span>✓</span> Challenge Solved
                  </div>
                ) : (
                  <div className="flex gap-2">
                    <input
                      type="text"
                      placeholder="FLAG{...}"
                      value={flags[challenge.id] || ''}
                      onChange={(e) => handleFlagChange(challenge.id, e.target.value)}
                      onKeyDown={(e) => e.key === 'Enter' && submitFlag(challenge.id)}
                      className="flex-1 px-3 py-2 bg-cyber-bg border border-cyber-border rounded text-sm text-gray-200 placeholder-gray-600 font-mono focus:outline-none focus:border-neon-green/50 transition-all"
                    />
                    <button
                      onClick={() => submitFlag(challenge.id)}
                      disabled={submitting[challenge.id] || !flags[challenge.id]?.trim()}
                      className="px-4 py-2 bg-neon-green/10 border border-neon-green/40 text-neon-green rounded text-sm font-semibold hover:bg-neon-green/20 transition-all disabled:opacity-30 disabled:cursor-not-allowed"
                    >
                      {submitting[challenge.id] ? '...' : 'Submit'}
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
