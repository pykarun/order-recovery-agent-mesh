import { useEffect, useState } from 'react'
import {
  Bot,
  Check,
  ChevronRight,
  CircleDollarSign,
  Clock3,
  Database,
  Network,
  Play,
  ShieldCheck,
  Sparkles,
  Wrench,
  X,
} from 'lucide-react'
import { api } from './api'
import type { CaseDefinition, CaseRun, EventKind } from './types'

const kindMeta: Record<EventKind, { label: string; icon: typeof Network }> = {
  a2a: { label: 'A2A', icon: Network },
  mcp: { label: 'MCP', icon: Database },
  tool: { label: 'Tool', icon: Wrench },
  decision: { label: 'Decision', icon: Sparkles },
  human: { label: 'Human', icon: ShieldCheck },
}

function App() {
  const [cases, setCases] = useState<CaseDefinition[]>([])
  const [selectedId, setSelectedId] = useState('policy-exception')
  const [run, setRun] = useState<CaseRun | null>(null)
  const [filter, setFilter] = useState<EventKind | 'all'>('all')
  const [running, setRunning] = useState(false)
  const [error, setError] = useState('')
  const [approval, setApproval] = useState('')
  const [note, setNote] = useState('')

  useEffect(() => {
    api.cases().then(setCases).catch(() => setError('Start the FastAPI server to load the live case scenarios.'))
  }, [])

  const selectedCase = cases.find((item) => item.id === selectedId)
  const events = run?.events.filter((event) => filter === 'all' || event.kind === filter) ?? []

  const runCase = async () => {
    setRunning(true)
    setError('')
    setApproval('')
    try {
      setRun(await api.run(selectedId))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'The workflow could not run.')
    } finally {
      setRunning(false)
    }
  }

  const decide = async (approved: boolean) => {
    try {
      const result = await api.approve(selectedId, approved, note)
      setApproval(result.status)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Approval could not be recorded.')
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-lockup">
          <span className="brand-mark"><Network size={20} /></span>
          <div><p className="eyebrow">Agent operations</p><h1>Order Recovery Mesh</h1></div>
        </div>
        <div className="header-status">
          <span className="pulse" /> API connected
          <span className="status-chip">LOCAL DEMO</span>
        </div>
      </header>

      <div className="workspace">
        <aside className="sidebar">
          <div className="sidebar-heading"><span>Case queue</span><span className="count">{cases.length || 3}</span></div>
          <div className="case-list">
            {(cases.length ? cases : [
              { id: 'policy-exception', name: 'Policy exception', order_id: 'ORD-4821', value: 1200 },
              { id: 'automatic-replacement', name: 'Standard replacement', order_id: 'ORD-7714', value: 189 },
              { id: 'manual-review', name: 'Manual review', order_id: 'ORD-9038', value: 2400 },
            ] as CaseDefinition[]).map((item) => (
              <button className={`case-option ${selectedId === item.id ? 'active' : ''}`} key={item.id} onClick={() => { setSelectedId(item.id); setRun(null); setApproval('') }}>
                <span className="case-icon">{item.id === 'manual-review' ? <ShieldCheck size={17} /> : <Bot size={17} />}</span>
                <span><strong>{item.name}</strong><small>{item.order_id} · ${item.value.toLocaleString()}</small></span>
                <ChevronRight size={15} />
              </button>
            ))}
          </div>
          <div className="protocol-key">
            <p className="eyebrow">Protocol legend</p>
            <div><span className="legend-dot a2a" />Agent-to-agent</div>
            <div><span className="legend-dot mcp" />MCP tool call</div>
            <div><span className="legend-dot tool" />Local tool</div>
          </div>
        </aside>

        <section className="main-content">
          <div className="case-header">
            <div>
              <p className="eyebrow">Case {selectedCase?.order_id ?? 'ORD-4821'}</p>
              <h2>{selectedCase?.product ?? 'Aurora X1 Camera'}</h2>
              <p className="lede">{selectedCase?.description ?? 'A high-value camera arrived damaged one day after the return window closed.'}</p>
            </div>
            <button className="primary-button" onClick={runCase} disabled={running}>
              <Play size={16} fill="currentColor" /> {running ? 'Agents working…' : 'Run agent mesh'}
            </button>
          </div>

          {error && <div className="error-banner">{error}</div>}

          <div className="stats-row">
            <div className="stat"><CircleDollarSign size={18} /><span>Order value<strong>${selectedCase?.value.toLocaleString() ?? '1,200'}</strong></span></div>
            <div className="stat"><Clock3 size={18} /><span>Case age<strong>{selectedCase?.days_since_delivery ?? 31} days</strong></span></div>
            <div className="stat"><ShieldCheck size={18} /><span>Prior claims<strong>{selectedCase?.prior_claims ?? 0}</strong></span></div>
            <div className="stat"><Database size={18} /><span>Inventory<strong>{selectedCase?.inventory_available ? 'Available' : 'Unavailable'}</strong></span></div>
          </div>

          <div className="content-grid">
            <section className="trace-panel">
              <div className="panel-title">
                <div><p className="eyebrow">Observable workflow</p><h3>Execution trace</h3></div>
                <span className="elapsed">{run ? `${run.elapsed_ms} ms` : 'Ready'}</span>
              </div>
              <div className="filters">
                {(['all', 'a2a', 'mcp', 'tool', 'decision'] as const).map((kind) => (
                  <button className={filter === kind ? 'selected' : ''} onClick={() => setFilter(kind)} key={kind}>{kind === 'all' ? 'All events' : kindMeta[kind].label}</button>
                ))}
              </div>
              <div className="event-list">
                {!run ? <div className="empty-state"><Network size={28} /><strong>No execution yet</strong><span>Run the agent mesh to inspect task delegation and tool evidence.</span></div> : events.map((event) => {
                  const meta = kindMeta[event.kind]
                  const Icon = meta.icon
                  return <article className={`event-row ${event.kind}`} key={event.id}>
                    <span className="event-icon"><Icon size={15} /></span>
                    <div className="event-copy"><div><span className={`kind-tag ${event.kind}`}>{meta.label}</span><time>{new Date(event.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}</time></div><strong>{event.summary}</strong><code>{event.action}</code></div>
                  </article>
                })}
              </div>
            </section>

            <aside className="decision-column">
              <section className={`resolution-card ${run ? 'ready' : ''}`}>
                <p className="eyebrow">Resolution agent</p>
                <h3>{run?.resolution.title ?? 'Awaiting evidence'}</h3>
                <p>{run?.resolution.rationale ?? 'Customer, fulfillment, and policy agents will return evidence before a resolution is recommended.'}</p>
                {run && <>
                  <div className="risk-line"><span>Risk score</span><strong>{run.resolution.risk_score}/100</strong></div>
                  <div className="risk-track"><span style={{ width: `${run.resolution.risk_score}%` }} /></div>
                  {run.llm_explanation && <p className="llm-explanation">{run.llm_explanation}</p>}
                  <p className="runtime">{run.llm_provider} · deterministic policy controls</p>
                </>}
              </section>

              <section className="evidence-card">
                <p className="eyebrow">Evidence & policy</p>
                {!run ? <p className="muted">No evidence collected.</p> : run.resolution.evidence.map((item) => <div className="evidence-row" key={item.label}><span><small>{item.source}</small>{item.label}</span><strong>{item.value}</strong></div>)}
              </section>

              <section className="approval-card">
                <div className="approval-heading"><ShieldCheck size={18} /><div><p className="eyebrow">Human checkpoint</p><strong>{approval || 'No action executed'}</strong></div></div>
                {run?.resolution.requires_human_approval && !approval ? <>
                  <textarea aria-label="Reviewer note" placeholder="Add a reviewer note…" value={note} onChange={(event) => setNote(event.target.value)} />
                  <div className="approval-actions"><button className="reject-button" onClick={() => decide(false)}><X size={15} /> Reject</button><button className="approve-button" onClick={() => decide(true)}><Check size={15} /> Approve</button></div>
                </> : <p className="muted">{approval ? 'Decision recorded in the demo. No external action was taken.' : 'High-value or exceptional outcomes require approval.'}</p>}
              </section>
            </aside>
          </div>
        </section>
      </div>
    </main>
  )
}

export default App
