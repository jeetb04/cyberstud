import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../App';
import API from '../api/axios';

const ICON_MAP = {
  globe: '\uD83C\uDF10',
  wifi: '\uD83D\uDCE1',
  lock: '\uD83D\uDD12',
  cpu: '\uD83D\uDCBB',
  shield: '\uD83D\uDEE1\uFE0F',
  search: '\uD83D\uDD0D',
  target: '\uD83C\uDFAF',
};

const DIFFICULTY_STYLES = {
  beginner: 'text-green-400 border-green-400 bg-green-400/10',
  intermediate: 'text-yellow-400 border-yellow-400 bg-yellow-400/10',
  advanced: 'text-red-400 border-red-400 bg-red-400/10',
};

export default function LearningPaths() {
  const { user } = useAuth();
  const [paths, setPaths] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [difficultyFilter, setDifficultyFilter] = useState('all');
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [expandedPath, setExpandedPath] = useState(null);
  const [expandedDetail, setExpandedDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [startingPath, setStartingPath] = useState(null);

  const fetchPaths = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await API.get('/learning/paths');
      setPaths(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load learning paths');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPaths();
  }, []);

  const handleExpand = async (pathId) => {
    if (expandedPath === pathId) {
      setExpandedPath(null);
      setExpandedDetail(null);
      return;
    }
    setExpandedPath(pathId);
    setDetailLoading(true);
    try {
      const res = await API.get(`/learning/paths/${pathId}`);
      setExpandedDetail(res.data);
    } catch {
      setExpandedDetail(null);
    } finally {
      setDetailLoading(false);
    }
  };

  const handleStart = async (pathId, e) => {
    e.stopPropagation();
    setStartingPath(pathId);
    try {
      await API.post(`/learning/paths/${pathId}/start`);
      await fetchPaths();
      // Refresh detail if expanded
      if (expandedPath === pathId) {
        const res = await API.get(`/learning/paths/${pathId}`);
        setExpandedDetail(res.data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start path');
    } finally {
      setStartingPath(null);
    }
  };

  const categories = [...new Set(paths.map((p) => p.category).filter(Boolean))];

  const filtered = paths.filter((p) => {
    if (difficultyFilter !== 'all' && p.difficulty !== difficultyFilter) return false;
    if (categoryFilter !== 'all' && p.category !== categoryFilter) return false;
    return true;
  });

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex items-center justify-center h-64">
          <div className="text-neon-green font-mono text-lg animate-pulse">
            Loading learning paths...
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 font-mono">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">Learning Paths</h1>
        <p className="text-gray-500 mt-1">
          Structured journeys to master cybersecurity skills
        </p>
      </div>

      {/* Error */}
      {error && (
        <div className="bg-red-900/30 border border-red-500 rounded-lg p-4 text-red-400 font-mono mb-6">
          {error}
        </div>
      )}

      {/* Filter Bar */}
      <div className="flex flex-wrap gap-4 mb-6">
        <div>
          <label className="text-xs text-gray-500 uppercase tracking-wider block mb-1">Difficulty</label>
          <select
            value={difficultyFilter}
            onChange={(e) => setDifficultyFilter(e.target.value)}
            className="bg-cyber-card border border-cyber-border text-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:border-neon-green"
          >
            <option value="all">All</option>
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
        </div>
        <div>
          <label className="text-xs text-gray-500 uppercase tracking-wider block mb-1">Category</label>
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="bg-cyber-card border border-cyber-border text-gray-300 rounded px-3 py-1.5 text-sm focus:outline-none focus:border-neon-green"
          >
            <option value="all">All</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Paths Grid */}
      {filtered.length === 0 ? (
        <div className="text-gray-500 text-center py-12">No learning paths match your filters.</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {filtered.map((path) => {
            const isExpanded = expandedPath === path.id;
            const detail = isExpanded ? expandedDetail : null;
            const userProgress = detail?.user_progress;
            const progressPct = userProgress
              ? userProgress.total_challenges > 0
                ? Math.round((userProgress.solved_count / userProgress.total_challenges) * 100)
                : 0
              : null;
            const diffStyle = DIFFICULTY_STYLES[path.difficulty] || 'text-gray-400 border-gray-400';
            const icon = ICON_MAP[path.icon] || '\uD83D\uDCBB';

            return (
              <div key={path.id} className="bg-cyber-card border border-cyber-border rounded-lg shadow-neon overflow-hidden">
                {/* Card Header - clickable */}
                <div
                  className="p-5 cursor-pointer hover:bg-cyber-bg/50 transition-colors"
                  onClick={() => handleExpand(path.id)}
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <span className="text-3xl">{icon}</span>
                      <div>
                        <h3 className="text-lg font-bold text-gray-100">{path.name}</h3>
                        <div className="flex items-center gap-2 mt-1">
                          <span className={`text-xs px-2 py-0.5 border rounded-full ${diffStyle}`}>
                            {path.difficulty}
                          </span>
                          {path.category && (
                            <span className="text-xs text-gray-500">{path.category}</span>
                          )}
                        </div>
                      </div>
                    </div>
                    <span className="text-gray-600 text-sm">
                      {isExpanded ? '\u25B2' : '\u25BC'}
                    </span>
                  </div>

                  <p className="text-sm text-gray-400 mb-3 line-clamp-2">
                    {path.description}
                  </p>

                  <div className="flex items-center justify-between text-xs text-gray-500">
                    <span>{path.challenge_count} challenges</span>
                    <span>{path.estimated_hours}h estimated</span>
                  </div>

                  {/* Progress bar / Continue / Completed / Start button */}
                  <div className="mt-4">
                    {userProgress ? (
                      <div>
                        <div className="flex justify-between text-xs text-gray-500 mb-1">
                          <span>{userProgress.solved_count}/{userProgress.total_challenges} completed</span>
                          <span>{progressPct}%</span>
                        </div>
                        <div className="w-full bg-gray-800 rounded-full h-2 mb-3">
                          <div
                            className="bg-neon-green h-2 rounded-full transition-all duration-500"
                            style={{ width: `${progressPct}%` }}
                          />
                        </div>
                        {userProgress.completed_at ? (
                          <div className="bg-yellow-500/10 border border-yellow-400/40 text-yellow-300 rounded px-3 py-2 text-xs font-bold flex items-center justify-center gap-2">
                            <span className="text-base">🏆</span>
                            Completed {new Date(userProgress.completed_at).toLocaleDateString()}
                          </div>
                        ) : (() => {
                          // Find the next unsolved challenge in the loaded detail
                          const nextCh = detail?.challenges?.find(c => !c.solved);
                          const nextId = nextCh?.id ?? detail?.challenges?.find(c => c.order === userProgress.current_challenge_order)?.id;
                          if (!nextId) return null;
                          return (
                            <Link
                              to={`/ctf?fromPath=${path.id}&challengeId=${nextId}`}
                              onClick={(e) => e.stopPropagation()}
                              className="block w-full text-center bg-neon-green/10 border border-neon-green text-neon-green rounded px-4 py-2 text-sm font-bold hover:bg-neon-green/20 transition-colors"
                            >
                              Continue → Step {userProgress.current_challenge_order}/{userProgress.total_challenges}
                            </Link>
                          );
                        })()}
                      </div>
                    ) : (
                      <button
                        onClick={(e) => handleStart(path.id, e)}
                        disabled={startingPath === path.id}
                        className="w-full bg-neon-green/10 border border-neon-green text-neon-green rounded px-4 py-2 text-sm font-bold hover:bg-neon-green/20 transition-colors disabled:opacity-50"
                      >
                        {startingPath === path.id ? 'Starting...' : 'Start Path'}
                      </button>
                    )}
                  </div>
                </div>

                {/* Expanded Detail */}
                {isExpanded && (
                  <div className="border-t border-cyber-border p-5 bg-cyber-bg/30">
                    {detailLoading ? (
                      <div className="text-neon-green text-sm animate-pulse">Loading challenges...</div>
                    ) : detail?.challenges ? (
                      <div>
                        <h4 className="text-sm font-bold text-gray-300 mb-3 uppercase tracking-wider">
                          Challenge List
                        </h4>
                        <div className="space-y-2">
                          {detail.challenges.map((ch) => {
                            const chDiffColor =
                              ch.difficulty === 'easy' ? 'text-green-400' :
                              ch.difficulty === 'medium' ? 'text-yellow-400' :
                              ch.difficulty === 'hard' ? 'text-red-400' :
                              'text-gray-400';
                            return (
                              <div
                                key={ch.id}
                                className="flex items-center justify-between bg-cyber-card border border-cyber-border rounded px-3 py-2"
                              >
                                <div className="flex items-center gap-2">
                                  <span className={ch.solved ? 'text-neon-green' : 'text-gray-600'}>
                                    {ch.solved ? '\u2713' : '\u25CB'}
                                  </span>
                                  <span className={`text-sm ${ch.solved ? 'text-gray-300' : 'text-gray-400'}`}>
                                    {ch.order}. {ch.title}
                                  </span>
                                </div>
                                <div className="flex items-center gap-3 text-xs">
                                  <span className={chDiffColor}>{ch.difficulty}</span>
                                  <span className="text-gray-500">{ch.points} pts</span>
                                </div>
                              </div>
                            );
                          })}
                        </div>
                        {!detail.user_progress && (
                          <button
                            onClick={(e) => handleStart(path.id, e)}
                            disabled={startingPath === path.id}
                            className="mt-4 w-full bg-neon-green/10 border border-neon-green text-neon-green rounded px-4 py-2 text-sm font-bold hover:bg-neon-green/20 transition-colors disabled:opacity-50"
                          >
                            {startingPath === path.id ? 'Starting...' : 'Start Path'}
                          </button>
                        )}
                        <Link
                          to={`/ctf-designer?pathId=${path.id}`}
                          className="mt-2 block w-full text-center bg-neon-cyan/10 border border-neon-cyan/30 text-neon-cyan rounded px-4 py-2 text-sm font-bold hover:bg-neon-cyan/20 transition-colors"
                        >
                          + Generate Challenge for this Path
                        </Link>
                      </div>
                    ) : (
                      <div className="text-gray-500 text-sm">Could not load path details.</div>
                    )}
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
