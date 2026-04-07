import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../App';
import API from '../api/axios';

export default function Scoreboard() {
  const { user } = useAuth();
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);
  const intervalRef = useRef(null);

  const fetchScoreboard = async () => {
    try {
      const res = await API.get('/ctf/scoreboard');
      setEntries(res.data);
      setLastUpdated(new Date());
    } catch {
      // silent fail
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchScoreboard();
    intervalRef.current = setInterval(fetchScoreboard, 30000);
    return () => clearInterval(intervalRef.current);
  }, []);

  const trophyIcon = (rank) => {
    if (rank === 1) return '🥇';
    if (rank === 2) return '🥈';
    if (rank === 3) return '🥉';
    return `#${rank}`;
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <svg className="animate-spin h-8 w-8 text-neon-green mx-auto mb-3" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          <p className="text-gray-500 font-mono text-sm">Loading scoreboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-100">
            <span className="text-neon-cyan">🏆</span> Scoreboard
          </h1>
          <p className="text-gray-500 mt-1 font-mono text-sm">// Live Rankings :: Auto-refresh every 30s</p>
        </div>
        <div className="text-right">
          <button
            onClick={fetchScoreboard}
            className="px-3 py-1.5 text-sm text-neon-cyan border border-neon-cyan/30 rounded hover:bg-neon-cyan/10 transition-all"
          >
            Refresh
          </button>
          {lastUpdated && (
            <p className="text-xs text-gray-600 mt-1 font-mono">
              Updated: {lastUpdated.toLocaleTimeString()}
            </p>
          )}
        </div>
      </div>

      {entries.length === 0 ? (
        <div className="text-center py-16 bg-cyber-card border border-cyber-border rounded-lg">
          <div className="text-5xl mb-4 opacity-30">🏆</div>
          <p className="text-gray-500 font-mono">// No scores yet. Be the first to solve a challenge!</p>
        </div>
      ) : (
        <div className="bg-cyber-card border border-cyber-border rounded-lg overflow-hidden">
          {/* Table header */}
          <div className="grid grid-cols-12 gap-4 px-6 py-3 bg-cyber-surface border-b border-cyber-border text-xs text-gray-500 font-mono uppercase tracking-wider">
            <div className="col-span-2">Rank</div>
            <div className="col-span-5">Player</div>
            <div className="col-span-3 text-right">Score</div>
            <div className="col-span-2 text-right">Solved</div>
          </div>

          {/* Rows */}
          {entries.map((entry, idx) => {
            const rank = idx + 1;
            const isMe = entry.user_id === user?.id;
            const isTop3 = rank <= 3;

            return (
              <div
                key={entry.user_id}
                className={`grid grid-cols-12 gap-4 px-6 py-4 border-b border-cyber-border/50 transition-all ${
                  isMe
                    ? 'bg-neon-green/5 border-l-2 border-l-neon-green'
                    : 'hover:bg-white/[0.02]'
                } ${isTop3 ? 'bg-white/[0.01]' : ''}`}
              >
                {/* Rank */}
                <div className="col-span-2 flex items-center">
                  <span className={`text-lg ${isTop3 ? '' : 'text-gray-500 font-mono text-sm'}`}>
                    {trophyIcon(rank)}
                  </span>
                </div>

                {/* Username */}
                <div className="col-span-5 flex items-center gap-2">
                  <span className={`font-medium ${isMe ? 'text-neon-green' : 'text-gray-200'}`}>
                    {entry.username}
                  </span>
                  {isMe && (
                    <span className="text-xs bg-neon-green/10 text-neon-green px-1.5 py-0.5 rounded border border-neon-green/30">
                      YOU
                    </span>
                  )}
                </div>

                {/* Score */}
                <div className="col-span-3 flex items-center justify-end">
                  <span className={`font-bold font-mono ${isTop3 ? 'text-neon-cyan text-lg' : 'text-gray-300'}`}>
                    {entry.total_score}
                  </span>
                  <span className="text-xs text-gray-600 ml-1">pts</span>
                </div>

                {/* Challenges solved */}
                <div className="col-span-2 flex items-center justify-end">
                  <span className="text-gray-400 font-mono">{entry.challenges_solved}</span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
