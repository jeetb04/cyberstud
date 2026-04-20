import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import API from '../api/axios';

export default function CurateQueue() {
  const [drafts, setDrafts] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [audit, setAudit] = useState([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [tab, setTab] = useState('queue');

  const load = async () => {
    setLoading(true);
    try {
      const [d, m, a] = await Promise.all([
        API.get('/admin/council/drafts'),
        API.get('/admin/quality-metrics'),
        API.get('/admin/audit?limit=50'),
      ]);
      setDrafts(d.data);
      setMetrics(m.data);
      setAudit(a.data.items || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const act = async (id, action) => {
    const reason = action === 'reject' ? window.prompt('Rejection reason?') || '' : '';
    try {
      await API.post(`/admin/council/curate/${id}`, { action, reason });
      await load();
    } catch (err) {
      alert(err.response?.data?.detail || 'Action failed');
    }
  };

  const runCycle = async () => {
    setRunning(true);
    try {
      const { data } = await API.post('/admin/council/run-cycle');
      alert(`Cycle done — drafted ${data.drafted_count}, rejected ${data.rejected_count}`);
      await load();
    } catch (err) {
      alert(err.response?.data?.detail || 'Cycle failed');
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="min-h-screen p-6 text-cyber-text">
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center justify-between mb-4">
          <Link to="/admin" className="text-cyber-green hover:underline">&larr; Admin</Link>
          <button
            onClick={runCycle}
            disabled={running}
            className="bg-cyber-green text-black font-semibold px-4 py-2 rounded hover:opacity-90 disabled:opacity-50"
          >
            {running ? 'Running...' : 'Run content cycle now'}
          </button>
        </div>
        <h1 className="text-2xl font-bold mb-4">AI Council — Content Curation</h1>

        {metrics && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <Metric label="Published" value={metrics.published} />
            <Metric label="Drafts" value={metrics.drafts_awaiting_curation} highlight />
            <Metric label="Rejected" value={metrics.rejected} />
            <Metric label="Quarantined" value={metrics.quarantined} />
            <Metric label="Generated/Authored" value={`${(metrics.generated_vs_authored_ratio * 100).toFixed(0)}%`} />
            <Metric label="Governor reject rate" value={`${(metrics.governor_rejection_rate * 100).toFixed(0)}%`} />
            <Metric label="Open reports" value={metrics.reports_open} />
            <Metric label="Total reports" value={metrics.reports_total} />
          </div>
        )}

        <div className="flex gap-3 mb-4 border-b border-cyber-green/20">
          {['queue', 'audit'].map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-3 py-2 ${tab === t ? 'border-b-2 border-cyber-green text-cyber-green' : 'text-cyber-text/70'}`}
            >
              {t === 'queue' ? `Curate Queue (${drafts.length})` : 'Audit Feed'}
            </button>
          ))}
        </div>

        {loading && <p>Loading...</p>}

        {!loading && tab === 'queue' && (
          <ul className="space-y-3">
            {drafts.length === 0 && <p className="text-cyber-text/60">No drafts awaiting curation.</p>}
            {drafts.map((d) => (
              <li key={d.id} className="border border-cyber-green/30 rounded p-4 bg-black/40">
                <div className="flex items-start justify-between mb-2">
                  <div>
                    <div className="font-semibold text-cyber-green">{d.title}</div>
                    <div className="text-xs text-cyber-text/60">
                      {d.category} · {d.difficulty} · {d.points} pts · quality {d.quality_score ?? '—'}
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <button onClick={() => act(d.id, 'approve')} className="bg-cyber-green text-black font-semibold px-3 py-1 rounded text-sm">Approve</button>
                    <button onClick={() => act(d.id, 'reject')} className="bg-red-500 text-black font-semibold px-3 py-1 rounded text-sm">Reject</button>
                  </div>
                </div>
                <p className="text-sm text-cyber-text/90">{d.description}</p>
                <div className="text-xs text-cyber-text/50 mt-2 font-mono">flag: {d.flag}</div>
                {d.verification_log && (
                  <pre className="text-xs text-cyber-text/40 mt-2 whitespace-pre-wrap">{d.verification_log}</pre>
                )}
              </li>
            ))}
          </ul>
        )}

        {!loading && tab === 'audit' && (
          <ul className="space-y-1 text-xs font-mono">
            {audit.length === 0 && <p className="text-cyber-text/60">No audit events.</p>}
            {audit.map((e) => (
              <li key={e.id} className="border-b border-cyber-green/10 py-1">
                <span className={e.success ? 'text-cyber-green' : 'text-red-400'}>{e.action}</span>
                {' · '}
                <span className="text-cyber-text/70">{e.username || '(anon)'}</span>
                {' · '}
                <span className="text-cyber-text/50">{e.ip}</span>
                {' · '}
                <span className="text-cyber-text/40">{new Date(e.created_at).toLocaleString()}</span>
                {e.detail && <div className="text-cyber-text/60 ml-6">{e.detail}</div>}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function Metric({ label, value, highlight }) {
  return (
    <div className={`border rounded p-3 bg-black/40 ${highlight ? 'border-cyber-green' : 'border-cyber-green/20'}`}>
      <div className="text-xs text-cyber-text/60">{label}</div>
      <div className="text-xl font-bold text-cyber-green">{value}</div>
    </div>
  );
}
