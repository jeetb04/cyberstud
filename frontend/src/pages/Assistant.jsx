import React, { useState, useEffect, useRef } from 'react';
import API from '../api/axios';

const MODE_INFO = {
  single: {
    label: 'Single',
    description: 'Routes to the best AI expert for your question',
    color: 'text-neon-green',
    border: 'border-neon-green/30',
    bg: 'bg-neon-green/5',
  },
  council: {
    label: 'Council',
    description: 'All 5 AI experts discuss and synthesize an answer',
    color: 'text-neon-cyan',
    border: 'border-neon-cyan/30',
    bg: 'bg-neon-cyan/5',
  },
  debate: {
    label: 'Debate',
    description: 'AI experts debate the topic in 2 rounds + verdict',
    color: 'text-yellow-400',
    border: 'border-yellow-500/30',
    bg: 'bg-yellow-500/5',
  },
  mentor: {
    label: 'Mentor',
    description: 'Adaptive tutoring based on your rank and skills',
    color: 'text-purple-400',
    border: 'border-purple-500/30',
    bg: 'bg-purple-500/5',
  },
};

const PROVIDER_COLORS = {
  openai: 'text-green-400',
  claude: 'text-orange-400',
  gemini: 'text-blue-400',
  groq: 'text-yellow-400',
  mistral: 'text-red-400',
};

const ICON_MAP = {
  shield: '🛡️',
  code: '💻',
  wifi: '📡',
  zap: '⚡',
  scale: '⚖️',
};

function MarkdownRenderer({ text }) {
  if (!text) return null;
  const html = text
    .replace(/```(\w*)\n([\s\S]*?)```/g, '<pre class="bg-black/50 rounded p-3 my-2 overflow-x-auto text-sm border border-cyber-border"><code>$2</code></pre>')
    .replace(/`([^`]+)`/g, '<code class="bg-black/40 px-1.5 py-0.5 rounded text-neon-cyan text-sm">$1</code>')
    .replace(/\*\*(.+?)\*\*/g, '<strong class="text-white">$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^### (.+)$/gm, '<h3 class="text-lg font-bold text-neon-green mt-3 mb-1">$1</h3>')
    .replace(/^## (.+)$/gm, '<h2 class="text-xl font-bold text-neon-green mt-4 mb-2">$1</h2>')
    .replace(/^# (.+)$/gm, '<h1 class="text-2xl font-bold text-neon-green mt-4 mb-2">$1</h1>')
    .replace(/^- (.+)$/gm, '<li class="ml-4 list-disc text-gray-300">$1</li>')
    .replace(/^(\d+)\. (.+)$/gm, '<li class="ml-4 list-decimal text-gray-300">$2</li>')
    .replace(/\n\n/g, '<br/><br/>')
    .replace(/\n/g, '<br/>');
  return <div className="prose prose-invert max-w-none" dangerouslySetInnerHTML={{ __html: html }} />;
}

function CouncilResponses({ responses }) {
  const [expanded, setExpanded] = useState(null);
  if (!responses || responses.length === 0) return null;

  return (
    <div className="mt-4 border-t border-cyber-border pt-3">
      <p className="text-xs text-gray-500 mb-2 uppercase tracking-wider">Individual Expert Opinions</p>
      <div className="space-y-2">
        {responses.map((r, i) => (
          <div key={i} className="border border-cyber-border rounded bg-black/20">
            <button
              onClick={() => setExpanded(expanded === i ? null : i)}
              className="w-full flex items-center justify-between px-3 py-2 text-sm hover:bg-white/5 transition-colors"
            >
              <span className="flex items-center gap-2">
                <span>{ICON_MAP[r.icon] || '🤖'}</span>
                <span className={`font-medium ${PROVIDER_COLORS[r.provider] || 'text-gray-400'}`}>{r.name}</span>
                <span className="text-gray-500">({r.title})</span>
              </span>
              <span className="text-gray-600 text-xs">{r.latency}s {expanded === i ? '▲' : '▼'}</span>
            </button>
            {expanded === i && (
              <div className="px-3 pb-3 text-sm text-gray-300 border-t border-cyber-border/50 pt-2">
                <MarkdownRenderer text={r.response} />
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function DebateRounds({ round1, round2, verdict }) {
  const [showRounds, setShowRounds] = useState(false);
  if (!round1 && !round2) return null;

  return (
    <div className="mt-4 border-t border-cyber-border pt-3">
      <button
        onClick={() => setShowRounds(!showRounds)}
        className="text-xs text-yellow-500/70 uppercase tracking-wider hover:text-yellow-400 transition-colors"
      >
        {showRounds ? 'Hide' : 'Show'} Debate Rounds ({(round1?.length || 0) + (round2?.length || 0)} responses)
      </button>
      {showRounds && (
        <div className="mt-3 space-y-4">
          {round1 && round1.length > 0 && (
            <div>
              <p className="text-xs text-gray-500 mb-2 uppercase">Round 1 — Initial Positions</p>
              {round1.map((r, i) => (
                <div key={i} className="mb-2 p-2 rounded bg-black/20 border border-cyber-border/50">
                  <p className={`text-sm font-medium ${PROVIDER_COLORS[r.provider] || ''}`}>
                    {ICON_MAP[r.icon] || '🤖'} {r.name}
                  </p>
                  <div className="text-sm text-gray-300 mt-1">
                    <MarkdownRenderer text={r.response} />
                  </div>
                </div>
              ))}
            </div>
          )}
          {round2 && round2.length > 0 && (
            <div>
              <p className="text-xs text-gray-500 mb-2 uppercase">Round 2 — Rebuttals</p>
              {round2.map((r, i) => (
                <div key={i} className="mb-2 p-2 rounded bg-black/20 border border-cyber-border/50">
                  <p className={`text-sm font-medium ${PROVIDER_COLORS[r.provider] || ''}`}>
                    {ICON_MAP[r.icon] || '🤖'} {r.name}
                  </p>
                  <div className="text-sm text-gray-300 mt-1">
                    <MarkdownRenderer text={r.response} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function Assistant() {
  const [conversations, setConversations] = useState([]);
  const [activeConvo, setActiveConvo] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [mode, setMode] = useState('single');
  const [preferredModel, setPreferredModel] = useState('');
  const [loading, setLoading] = useState(false);
  const [councilStatus, setCouncilStatus] = useState({});
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    loadConversations();
    loadCouncilStatus();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadConversations = async () => {
    try {
      const res = await API.get('/assistant/conversations');
      setConversations(res.data);
    } catch (err) {
      console.error('Failed to load conversations:', err);
    }
  };

  const loadCouncilStatus = async () => {
    try {
      const res = await API.get('/assistant/status');
      setCouncilStatus(res.data);
    } catch (err) {
      console.error('Failed to load council status:', err);
    }
  };

  const loadConversation = async (id) => {
    try {
      const res = await API.get(`/assistant/conversations/${id}`);
      setActiveConvo(res.data);
      setMessages(res.data.messages);
      setMode(res.data.mode || 'single');
    } catch (err) {
      console.error('Failed to load conversation:', err);
    }
  };

  const startNewChat = () => {
    setActiveConvo(null);
    setMessages([]);
  };

  const deleteConversation = async (id, e) => {
    e.stopPropagation();
    try {
      await API.delete(`/assistant/conversations/${id}`);
      if (activeConvo?.id === id) {
        setActiveConvo(null);
        setMessages([]);
      }
      loadConversations();
    } catch (err) {
      console.error('Failed to delete:', err);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput('');
    setLoading(true);

    // Optimistic UI
    setMessages((prev) => [...prev, { role: 'user', content: userMessage, created_at: new Date().toISOString() }]);

    try {
      const res = await API.post('/assistant/chat', {
        message: userMessage,
        mode,
        conversation_id: activeConvo?.id || null,
        preferred_model: preferredModel || null,
      });

      const data = res.data;

      // If new conversation, set it as active
      if (!activeConvo) {
        setActiveConvo({ id: data.conversation_id, title: userMessage.slice(0, 60) });
      }

      const assistantMsg = {
        role: 'assistant',
        content: data.response,
        provider: data.provider,
        provider_name: data.provider_name,
        model: data.model,
        icon: data.icon,
        mode: data.mode,
        latency: data.latency,
        routed_to: data.routed_to,
        council_responses: data.council_responses,
        round1: data.round1,
        round2: data.round2,
        verdict: data.verdict,
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMsg]);
      loadConversations();
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Failed to get response. Please try again.';
      setMessages((prev) => [...prev, {
        role: 'assistant',
        content: `Error: ${errMsg}`,
        created_at: new Date().toISOString(),
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const availableModels = Object.entries(councilStatus).filter(([, v]) => v.available);

  return (
    <div className="flex h-[calc(100vh-64px)]">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-72' : 'w-0'} transition-all duration-300 overflow-hidden bg-cyber-card border-r border-cyber-border flex flex-col`}>
        <div className="p-3 border-b border-cyber-border">
          <button
            onClick={startNewChat}
            className="w-full px-4 py-2.5 bg-neon-green/10 border border-neon-green/30 text-neon-green rounded hover:bg-neon-green/20 transition-all text-sm font-medium"
          >
            + New Chat
          </button>
        </div>

        {/* Council Status */}
        <div className="p-3 border-b border-cyber-border">
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-2">AI Council</p>
          <div className="space-y-1">
            {Object.entries(councilStatus).map(([key, member]) => (
              <div key={key} className="flex items-center gap-2 text-xs">
                <span className={`w-2 h-2 rounded-full ${member.available ? 'bg-neon-green' : 'bg-red-500'}`} />
                <span>{ICON_MAP[member.icon] || '🤖'}</span>
                <span className={`${member.available ? PROVIDER_COLORS[key] : 'text-gray-600'}`}>
                  {member.name}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Conversations */}
        <div className="flex-1 overflow-y-auto">
          <p className="text-xs text-gray-500 uppercase tracking-wider p-3 pb-1">History</p>
          {conversations.map((c) => (
            <div
              key={c.id}
              onClick={() => loadConversation(c.id)}
              className={`px-3 py-2 cursor-pointer hover:bg-white/5 transition-colors border-l-2 group flex items-center justify-between ${
                activeConvo?.id === c.id ? 'border-neon-green bg-neon-green/5' : 'border-transparent'
              }`}
            >
              <div className="min-w-0">
                <p className="text-sm text-gray-300 truncate">{c.title}</p>
                <p className="text-xs text-gray-600">
                  {MODE_INFO[c.mode]?.label || c.mode} &middot; {c.message_count} msgs
                </p>
              </div>
              <button
                onClick={(e) => deleteConversation(c.id, e)}
                className="text-gray-600 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-all text-xs ml-2"
              >
                ✕
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <div className="bg-cyber-card border-b border-cyber-border px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="text-gray-400 hover:text-neon-green transition-colors"
            >
              {sidebarOpen ? '◀' : '▶'}
            </button>
            <div>
              <h2 className="text-neon-green font-bold text-lg">CyberShishya AI Assistant</h2>
              <p className="text-xs text-gray-500">Powered by 5 AI Models | Multi-Model Council</p>
            </div>
          </div>

          {/* Mode Selector */}
          <div className="flex items-center gap-2">
            {Object.entries(MODE_INFO).map(([key, info]) => (
              <button
                key={key}
                onClick={() => setMode(key)}
                className={`px-3 py-1.5 text-xs rounded border transition-all ${
                  mode === key
                    ? `${info.color} ${info.border} ${info.bg} font-medium`
                    : 'text-gray-500 border-cyber-border hover:text-gray-300 hover:border-gray-600'
                }`}
                title={info.description}
              >
                {info.label}
              </button>
            ))}
          </div>
        </div>

        {/* Model Selector (for single mode) */}
        {mode === 'single' && (
          <div className="bg-cyber-card/50 border-b border-cyber-border px-4 py-2 flex items-center gap-2">
            <span className="text-xs text-gray-500">Route to:</span>
            <button
              onClick={() => setPreferredModel('')}
              className={`px-2 py-1 text-xs rounded border transition-all ${
                !preferredModel
                  ? 'text-neon-green border-neon-green/30 bg-neon-green/10'
                  : 'text-gray-500 border-cyber-border hover:text-gray-300'
              }`}
            >
              Auto
            </button>
            {Object.entries(councilStatus).map(([key, member]) => (
              <button
                key={key}
                onClick={() => setPreferredModel(key)}
                disabled={!member.available}
                className={`px-2 py-1 text-xs rounded border transition-all ${
                  preferredModel === key
                    ? `${PROVIDER_COLORS[key]} border-current bg-current/10`
                    : member.available
                    ? 'text-gray-500 border-cyber-border hover:text-gray-300'
                    : 'text-gray-700 border-gray-800 cursor-not-allowed'
                }`}
              >
                {ICON_MAP[member.icon]} {member.name}
              </button>
            ))}
          </div>
        )}

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="text-6xl mb-4">🤖</div>
              <h3 className="text-2xl font-bold text-neon-green mb-2">CyberShishya AI Council</h3>
              <p className="text-gray-400 max-w-lg mb-6">
                Your personal cybersecurity mentor powered by 5 AI models.
                Ask anything about cybersecurity, CTF challenges, tools, techniques, or career guidance.
              </p>
              <div className="grid grid-cols-2 gap-3 max-w-lg">
                {[
                  'How do I exploit SQL injection?',
                  'Explain buffer overflow step by step',
                  'What tools should I learn for web pentesting?',
                  'How does the MITRE ATT&CK framework work?',
                ].map((q) => (
                  <button
                    key={q}
                    onClick={() => { setInput(q); }}
                    className="text-left text-sm text-gray-400 border border-cyber-border rounded-lg p-3 hover:bg-white/5 hover:text-gray-300 hover:border-neon-green/30 transition-all"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[80%] rounded-lg p-4 ${
                msg.role === 'user'
                  ? 'bg-neon-green/10 border border-neon-green/20 text-gray-200'
                  : 'bg-cyber-card border border-cyber-border text-gray-300'
              }`}>
                {/* Provider badge for assistant messages */}
                {msg.role === 'assistant' && msg.provider_name && (
                  <div className="flex items-center gap-2 mb-2 pb-2 border-b border-cyber-border/50">
                    <span>{ICON_MAP[msg.icon] || '🤖'}</span>
                    <span className={`text-sm font-medium ${PROVIDER_COLORS[msg.provider] || 'text-gray-400'}`}>
                      {msg.provider_name}
                    </span>
                    {msg.model && <span className="text-xs text-gray-600">({msg.model})</span>}
                    {msg.latency && <span className="text-xs text-gray-600 ml-auto">{msg.latency}s</span>}
                    {msg.routed_to && (
                      <span className="text-xs text-neon-green/50 ml-1">auto-routed</span>
                    )}
                  </div>
                )}

                {/* Mode badge for council/debate */}
                {msg.role === 'assistant' && msg.mode === 'council' && (
                  <div className="flex items-center gap-2 mb-2 pb-2 border-b border-neon-cyan/20">
                    <span className="text-neon-cyan text-sm font-medium">Council Synthesis</span>
                    <span className="text-xs text-gray-600">
                      ({msg.council_responses?.length || 0} experts consulted)
                    </span>
                  </div>
                )}

                {msg.role === 'assistant' && msg.mode === 'debate' && (
                  <div className="flex items-center gap-2 mb-2 pb-2 border-b border-yellow-500/20">
                    <span className="text-yellow-400 text-sm font-medium">Debate Verdict</span>
                  </div>
                )}

                <div className="text-sm leading-relaxed">
                  <MarkdownRenderer text={msg.content} />
                </div>

                {/* Council individual responses */}
                {msg.council_responses && <CouncilResponses responses={msg.council_responses} />}

                {/* Debate rounds */}
                {(msg.round1 || msg.round2) && (
                  <DebateRounds round1={msg.round1} round2={msg.round2} verdict={msg.verdict} />
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-cyber-card border border-cyber-border rounded-lg p-4 max-w-[80%]">
                <div className="flex items-center gap-2">
                  <div className="flex gap-1">
                    <span className="w-2 h-2 bg-neon-green rounded-full animate-bounce" style={{ animationDelay: '0s' }} />
                    <span className="w-2 h-2 bg-neon-cyan rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                    <span className="w-2 h-2 bg-yellow-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                    <span className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.3s' }} />
                    <span className="w-2 h-2 bg-red-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }} />
                  </div>
                  <span className="text-sm text-gray-500">
                    {mode === 'council' ? 'Consulting all 5 AI experts...' :
                     mode === 'debate' ? 'AI experts are debating...' :
                     mode === 'mentor' ? 'Your mentor is thinking...' :
                     'Thinking...'}
                  </span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="bg-cyber-card border-t border-cyber-border p-4">
          <div className="max-w-4xl mx-auto flex gap-3">
            <div className="flex-1 relative">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={
                  mode === 'mentor' ? 'Ask your mentor anything about cybersecurity...' :
                  mode === 'council' ? 'Ask the full AI Council a question...' :
                  mode === 'debate' ? 'Propose a topic for the AI experts to debate...' :
                  'Ask the CyberShishya AI Assistant...'
                }
                rows={1}
                className="w-full bg-black/30 border border-cyber-border rounded-lg px-4 py-3 text-gray-200 placeholder-gray-600 focus:border-neon-green/50 focus:outline-none resize-none text-sm"
                style={{ minHeight: '44px', maxHeight: '120px' }}
                onInput={(e) => {
                  e.target.style.height = 'auto';
                  e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px';
                }}
              />
            </div>
            <button
              onClick={sendMessage}
              disabled={loading || !input.trim()}
              className={`px-6 py-3 rounded-lg font-medium text-sm transition-all ${
                loading || !input.trim()
                  ? 'bg-gray-800 text-gray-600 cursor-not-allowed'
                  : `${MODE_INFO[mode].bg} ${MODE_INFO[mode].color} border ${MODE_INFO[mode].border} hover:brightness-125`
              }`}
            >
              {loading ? '...' : 'Send'}
            </button>
          </div>
          <div className="max-w-4xl mx-auto mt-2 flex items-center justify-between">
            <p className="text-xs text-gray-600">
              Mode: <span className={MODE_INFO[mode].color}>{MODE_INFO[mode].label}</span> &mdash; {MODE_INFO[mode].description}
            </p>
            <p className="text-xs text-gray-700">Shift+Enter for new line</p>
          </div>
        </div>
      </div>
    </div>
  );
}
