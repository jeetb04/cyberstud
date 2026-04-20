import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import API from '../api/axios';

export default function Writeups() {
  const { challengeId } = useParams();
  const [writeups, setWriteups] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [posting, setPosting] = useState(false);
  const [postMsg, setPostMsg] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const { data } = await API.get(`/community/challenges/${challengeId}/writeups`);
      setWriteups(data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load writeups');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [challengeId]);

  const submit = async (e) => {
    e.preventDefault();
    setPosting(true);
    setPostMsg(null);
    try {
      await API.post('/community/writeups', {
        challenge_id: parseInt(challengeId, 10),
        title,
        content_md: body,
      });
      setTitle('');
      setBody('');
      setPostMsg('Writeup posted!');
      await load();
    } catch (err) {
      setPostMsg(err.response?.data?.detail || 'Failed to post');
    } finally {
      setPosting(false);
    }
  };

  const vote = async (id, value) => {
    try {
      await API.post(`/community/writeups/${id}/vote`, { value });
      await load();
    } catch (err) {
      // ignore
    }
  };

  const report = async () => {
    const reason = window.prompt('Reason: broken_flag, unsolvable, offensive, other');
    if (!reason) return;
    const detail = window.prompt('Details (optional)') || '';
    try {
      await API.post(`/community/challenges/${challengeId}/report`, { challenge_id: parseInt(challengeId, 10), reason, detail });
      alert('Reported. Thanks for the feedback.');
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to report');
    }
  };

  return (
    <div className="min-h-screen p-6 text-cyber-text">
      <div className="max-w-3xl mx-auto">
        <div className="flex items-center justify-between mb-4">
          <Link to="/ctf" className="text-cyber-green hover:underline">&larr; Back to CTF</Link>
          <button onClick={report} className="text-xs text-red-400 hover:text-red-300">Report broken challenge</button>
        </div>
        <h1 className="text-2xl font-bold mb-4">Writeups for Challenge #{challengeId}</h1>

        {loading && <p>Loading...</p>}
        {error && <p className="text-red-400">{error}</p>}

        {!loading && writeups.length === 0 && (
          <p className="text-cyber-text/60">No writeups yet. Be the first to share once you solve.</p>
        )}

        <ul className="space-y-4">
          {writeups.map((w) => (
            <li key={w.id} className="border border-cyber-green/30 rounded p-4 bg-black/40">
              <div className="flex items-start justify-between mb-2">
                <div>
                  <div className="font-semibold text-cyber-green">{w.title}</div>
                  <div className="text-xs text-cyber-text/60">by {w.username} · votes {w.votes}</div>
                </div>
                <div className="flex gap-2">
                  <button onClick={() => vote(w.id, 1)} className="text-cyber-green hover:opacity-80">▲</button>
                  <button onClick={() => vote(w.id, -1)} className="text-red-400 hover:opacity-80">▼</button>
                </div>
              </div>
              {w.locked ? (
                <p className="text-cyber-text/50 italic">[Locked — solve this challenge first to read.]</p>
              ) : (
                <pre className="whitespace-pre-wrap text-sm text-cyber-text/90 font-mono">{w.content_md}</pre>
              )}
            </li>
          ))}
        </ul>

        <h2 className="text-xl font-bold mt-8 mb-3">Post your writeup</h2>
        <p className="text-xs text-cyber-text/60 mb-3">Only available after you solve the challenge.</p>
        <form onSubmit={submit} className="space-y-3">
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Title"
            className="w-full bg-black border border-cyber-green/30 rounded px-3 py-2 text-cyber-text"
            required
          />
          <textarea
            value={body}
            onChange={(e) => setBody(e.target.value)}
            placeholder="# Approach&#10;&#10;1. Recon&#10;2. Exploit&#10;3. Flag"
            rows={10}
            className="w-full bg-black border border-cyber-green/30 rounded px-3 py-2 text-cyber-text font-mono text-sm"
            required
          />
          <button
            type="submit"
            disabled={posting}
            className="bg-cyber-green text-black font-semibold px-4 py-2 rounded hover:opacity-90 disabled:opacity-50"
          >
            {posting ? 'Posting...' : 'Post writeup'}
          </button>
          {postMsg && <p className="text-sm">{postMsg}</p>}
        </form>
      </div>
    </div>
  );
}
