import React, { useState, useEffect } from 'react';
import { useAuth } from '../App';
import API from '../api/axios';

const RANK_COLORS = {
  'Script Kiddie': 'text-gray-400 border-gray-400',
  'Apprentice': 'text-neon-green border-neon-green',
  'Hacker': 'text-neon-cyan border-neon-cyan',
  'Pro Hacker': 'text-blue-400 border-blue-400',
  'Elite': 'text-purple-400 border-purple-400',
  'Master': 'text-yellow-400 border-yellow-400',
  'Guru': 'text-orange-400 border-orange-400',
  'Legend': 'text-red-400 border-red-400',
  'Omniscient': 'text-transparent bg-clip-text bg-gradient-to-r from-red-400 via-yellow-400 to-cyan-400 border-purple-400',
};

const RANK_THRESHOLDS = [
  { rank: 'Script Kiddie', xp: 0 },
  { rank: 'Apprentice', xp: 100 },
  { rank: 'Hacker', xp: 500 },
  { rank: 'Pro Hacker', xp: 1500 },
  { rank: 'Elite', xp: 4000 },
  { rank: 'Master', xp: 8000 },
  { rank: 'Guru', xp: 15000 },
  { rank: 'Legend', xp: 30000 },
  { rank: 'Omniscient', xp: 60000 },
];

const CATEGORY_COLORS = {
  web: 'bg-cyan-500',
  pwn: 'bg-red-500',
  crypto: 'bg-yellow-500',
  forensics: 'bg-purple-500',
  network: 'bg-blue-500',
  recon: 'bg-green-500',
  misc: 'bg-gray-500',
};

function getNextRankXP(currentXP) {
  for (let i = 0; i < RANK_THRESHOLDS.length; i++) {
    if (currentXP < RANK_THRESHOLDS[i].xp) {
      return RANK_THRESHOLDS[i].xp;
    }
  }
  return RANK_THRESHOLDS[RANK_THRESHOLDS.length - 1].xp;
}

function getCurrentRankXP(currentXP) {
  let threshold = 0;
  for (let i = 0; i < RANK_THRESHOLDS.length; i++) {
    if (currentXP >= RANK_THRESHOLDS[i].xp) {
      threshold = RANK_THRESHOLDS[i].xp;
    }
  }
  return threshold;
}

export default function Profile() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [allBadges, setAllBadges] = useState([]);
  const [progress, setProgress] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError('');
      try {
        const [profileRes, badgesRes, progressRes] = await Promise.all([
          API.get('/gamification/profile'),
          API.get('/gamification/badges'),
          API.get('/learning/progress'),
        ]);
        setProfile(profileRes.data);
        setAllBadges(badgesRes.data);
        setProgress(progressRes.data);
      } catch (err) {
        setError(err.response?.data?.detail || 'Failed to load profile data');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex items-center justify-center h-64">
          <div className="text-neon-green font-mono text-lg animate-pulse">
            Loading profile...
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-red-900/30 border border-red-500 rounded-lg p-4 text-red-400 font-mono">
          {error}
        </div>
      </div>
    );
  }

  const xp = progress?.total_xp || profile?.xp || 0;
  const rank = progress?.rank || profile?.rank || 'Script Kiddie';
  const streakDays = progress?.streak_days || profile?.streak_days || 0;
  const challengesSolved = progress?.challenges_solved || 0;
  const totalChallenges = progress?.total_challenges || 0;
  const pathsCompleted = progress?.paths_completed || 0;
  const earnedBadges = profile?.badges || [];
  const skills = progress?.skill_radar || profile?.skills || [];
  const recommended = progress?.recommended_challenges || [];

  const rankColorClass = RANK_COLORS[rank] || 'text-gray-400 border-gray-400';
  const nextRankXP = getNextRankXP(xp);
  const currentRankXP = getCurrentRankXP(xp);
  const xpProgress = nextRankXP > currentRankXP
    ? ((xp - currentRankXP) / (nextRankXP - currentRankXP)) * 100
    : 100;

  const earnedBadgeNames = new Set(earnedBadges.map((b) => b.badge_name));

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 font-mono">
      {/* Header */}
      <div className="mb-8 flex items-center gap-4">
        <div className="w-16 h-16 rounded-full bg-cyber-card border-2 border-cyber-border flex items-center justify-center text-2xl text-neon-green">
          {(user?.username || 'U')[0].toUpperCase()}
        </div>
        <div>
          <h1 className="text-3xl font-bold text-gray-100">
            {user?.username || 'Agent'}
          </h1>
          <span className={`inline-block mt-1 px-3 py-0.5 border rounded-full text-sm font-bold ${rankColorClass}`}>
            {rank}
          </span>
        </div>
      </div>

      {/* Stats Row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {/* XP */}
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 shadow-neon">
          <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">Experience</div>
          <div className="text-2xl font-bold text-neon-green">{xp.toLocaleString()} XP</div>
          <div className="mt-2">
            <div className="flex justify-between text-xs text-gray-500 mb-1">
              <span>{currentRankXP} XP</span>
              <span>{nextRankXP} XP</span>
            </div>
            <div className="w-full bg-gray-800 rounded-full h-2">
              <div
                className="bg-neon-green h-2 rounded-full transition-all duration-500"
                style={{ width: `${Math.min(xpProgress, 100)}%` }}
              />
            </div>
          </div>
        </div>

        {/* Streak */}
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 shadow-neon">
          <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">Streak</div>
          <div className="text-2xl font-bold text-orange-400">
            <span className="mr-1">&#128293;</span>{streakDays} days
          </div>
          <div className="text-xs text-gray-500 mt-2">Keep it going!</div>
        </div>

        {/* Challenges Solved */}
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 shadow-neon">
          <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">Challenges Solved</div>
          <div className="text-2xl font-bold text-neon-cyan">{challengesSolved}</div>
          <div className="text-xs text-gray-500 mt-2">of {totalChallenges} total</div>
        </div>

        {/* Paths Completed */}
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 shadow-neon">
          <div className="text-xs text-gray-500 uppercase tracking-wider mb-1">Paths Completed</div>
          <div className="text-2xl font-bold text-purple-400">{pathsCompleted}</div>
          <div className="text-xs text-gray-500 mt-2">learning paths</div>
        </div>
      </div>

      {/* Skill Radar */}
      <div className="bg-cyber-card border border-cyber-border rounded-lg p-6 mb-8 shadow-neon">
        <h2 className="text-xl font-bold text-gray-100 mb-4">Skill Radar</h2>
        {skills.length === 0 ? (
          <div className="text-gray-500 text-sm">No skill data yet. Solve some challenges to see your radar.</div>
        ) : (
          <div className="space-y-3">
            {skills.map((skill) => {
              const maxScore = skill.max_score || 100;
              const pct = Math.min((skill.score / maxScore) * 100, 100);
              const barColor = CATEGORY_COLORS[skill.category] || 'bg-gray-500';
              return (
                <div key={skill.category}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm text-gray-300 uppercase w-24">{skill.category}</span>
                    <span className="text-xs text-gray-500">
                      {skill.challenges_solved} solved &middot; {Math.round(pct)}%
                    </span>
                  </div>
                  <div className="w-full bg-gray-800 rounded-full h-3">
                    <div
                      className={`${barColor} h-3 rounded-full transition-all duration-700`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Badges Grid */}
      <div className="bg-cyber-card border border-cyber-border rounded-lg p-6 mb-8 shadow-neon">
        <h2 className="text-xl font-bold text-gray-100 mb-4">
          Badges
          <span className="text-sm text-gray-500 ml-2 font-normal">
            {earnedBadges.length} / {allBadges.length} earned
          </span>
        </h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {allBadges.map((badge) => {
            const earned = earnedBadgeNames.has(badge.name);
            const earnedData = earned
              ? earnedBadges.find((b) => b.badge_name === badge.name)
              : null;
            return (
              <div
                key={badge.name}
                className={`border border-cyber-border rounded-lg p-4 text-center transition-all ${
                  earned
                    ? 'bg-cyber-bg shadow-neon'
                    : 'bg-cyber-bg opacity-30'
                }`}
              >
                <div className="text-3xl mb-2">{badge.icon || '🏅'}</div>
                <div className={`text-sm font-bold ${earned ? 'text-neon-green' : 'text-gray-500'}`}>
                  {badge.name}
                </div>
                <div className="text-xs text-gray-500 mt-1">{badge.description}</div>
                {earnedData && (
                  <div className="text-xs text-gray-600 mt-2">
                    {new Date(earnedData.earned_at).toLocaleDateString()}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Recommended Challenges */}
      {recommended.length > 0 && (
        <div className="bg-cyber-card border border-cyber-border rounded-lg p-6 shadow-neon">
          <h2 className="text-xl font-bold text-gray-100 mb-4">Recommended Challenges</h2>
          <div className="space-y-3">
            {recommended.slice(0, 5).map((ch) => {
              const diffColor =
                ch.difficulty === 'easy' ? 'text-green-400 border-green-400' :
                ch.difficulty === 'medium' ? 'text-yellow-400 border-yellow-400' :
                ch.difficulty === 'hard' ? 'text-red-400 border-red-400' :
                'text-gray-400 border-gray-400';
              return (
                <div
                  key={ch.id}
                  className="flex items-center justify-between bg-cyber-bg border border-cyber-border rounded-lg p-4"
                >
                  <div>
                    <div className="text-gray-100 font-bold">{ch.title}</div>
                    <div className="text-xs text-gray-500 mt-1">
                      {ch.category} &middot; {ch.points} pts &middot;{' '}
                      <span className="italic">{ch.recommended_reason}</span>
                    </div>
                  </div>
                  <span className={`text-xs px-2 py-0.5 border rounded-full ${diffColor}`}>
                    {ch.difficulty}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
