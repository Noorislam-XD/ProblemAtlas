import React, { useState } from 'react'

const CAT_COLORS = {
  'developer-tools': '#4d9fff',
  'productivity':    '#00e5a0',
  'ai':              '#a855f7',
  'fintech':         '#ffd60a',
  'saas':            '#ff8c42',
  'health':          '#ff4d6d',
  'education':       '#00e5a0',
  'other':           '#8888aa',
}

const TREND_COLOR = { rising: '#00e5a0', stable: '#ffd60a', declining: '#ff4d6d' }
const TREND_ICON  = { rising: '↑', stable: '→', declining: '↓' }

function ScoreBar({ label, value, color }) {
  return (
    <div style={{ marginBottom: 6 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 3 }}>
        <span style={{ fontSize: 10, color: '#8888aa', fontFamily: 'Space Mono,monospace', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{label}</span>
        <span style={{ fontSize: 10, color, fontFamily: 'Space Mono,monospace', fontWeight: 700 }}>{value?.toFixed(1)}</span>
      </div>
      <div style={{ height: 3, background: '#1e1e2e', borderRadius: 2, overflow: 'hidden' }}>
        <div style={{ height: '100%', width: `${(value/10)*100}%`, background: color, borderRadius: 2, transition: 'width 0.6s ease', boxShadow: `0 0 6px ${color}66` }} />
      </div>
    </div>
  )
}

function Tag({ children, color }) {
  return (
    <span style={{ display: 'inline-block', padding: '2px 8px', background: color ? `${color}18` : '#14141f', border: `1px solid ${color || '#2a2a3e'}44`, borderRadius: 4, fontSize: 10, color: color || '#8888aa', fontFamily: 'Space Mono,monospace', marginRight: 4, marginBottom: 4 }}>
      {children}
    </span>
  )
}

export default function OpportunityCard({ opp, rank }) {
  const [expanded, setExpanded] = useState(false)
  const catColor = CAT_COLORS[opp.category] || CAT_COLORS.other
  const score = opp.scores?.final || 0
  const scoreColor = score >= 7.5 ? '#00e5a0' : score >= 5.5 ? '#ffd60a' : '#ff4d6d'
  const trend = opp.trend

  return (
    <div className="fade-up" style={{
      background: '#0f0f18', border: '1px solid #1e1e2e', borderRadius: 10,
      overflow: 'hidden', transition: 'border-color 0.2s',
      animationDelay: `${Math.min(rank * 0.05, 0.4)}s`, animationFillMode: 'both',
    }}
      onMouseEnter={e => e.currentTarget.style.borderColor = '#2a2a3e'}
      onMouseLeave={e => e.currentTarget.style.borderColor = '#1e1e2e'}
    >
      <div style={{ padding: '18px 20px', display: 'flex', gap: 14, alignItems: 'flex-start' }}>
        {/* Rank */}
        <div style={{ minWidth: 28, height: 28, background: '#14141f', border: '1px solid #2a2a3e', borderRadius: 6, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Space Mono,monospace', fontSize: 11, color: '#4a4a66', fontWeight: 700, flexShrink: 0 }}>
          {rank + 1}
        </div>

        {/* Content */}
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 7, alignItems: 'center' }}>
            <Tag color={catColor}>{opp.category || 'other'}</Tag>
            {trend && (
              <span style={{ fontSize: 11, color: TREND_COLOR[trend.direction] || '#8888aa', fontFamily: 'Space Mono,monospace' }}>
                {TREND_ICON[trend.direction]} {trend.direction}
              </span>
            )}
            {opp._meta?.contributor && (
              <a href={`https://github.com/${opp._meta.contributor}`} target="_blank" rel="noopener"
                style={{ fontSize: 10, color: '#4a4a66', fontFamily: 'Space Mono,monospace' }}>
                @{opp._meta.contributor}
              </a>
            )}
          </div>
          <h3 style={{ fontSize: 16, fontWeight: 700, color: '#e8e8f0', marginBottom: 6, fontFamily: 'Syne,sans-serif', lineHeight: 1.3 }}>
            {opp.title}
          </h3>
          <p style={{ fontSize: 13, color: '#8888aa', lineHeight: 1.55 }}>{opp.summary}</p>
        </div>

        {/* Score circle */}
        <div style={{ flexShrink: 0, width: 58, height: 58, borderRadius: '50%', border: `2px solid ${scoreColor}`, background: `${scoreColor}11`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 16px ${scoreColor}22` }}>
          <span style={{ fontFamily: 'Space Mono,monospace', fontSize: 19, fontWeight: 700, color: scoreColor, lineHeight: 1 }}>{score.toFixed(1)}</span>
          <span style={{ fontSize: 8, color: `${scoreColor}88`, fontFamily: 'Space Mono,monospace', marginTop: 2 }}>SCORE</span>
        </div>
      </div>

      {/* Score bars */}
      <div style={{ padding: '0 20px 16px', borderTop: '1px solid #1e1e2e', paddingTop: 14 }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 18px' }}>
          <ScoreBar label="Frequency"  value={opp.scores?.frequency}  color="#4d9fff" />
          <ScoreBar label="Severity"   value={opp.scores?.severity}   color="#ff4d6d" />
          <ScoreBar label="Market"     value={opp.scores?.market}     color="#00e5a0" />
          <ScoreBar label="Trend"      value={opp.scores?.trend}      color="#ffd60a" />
          <ScoreBar label="Comp. Gap"  value={opp.scores?.competition} color="#a855f7" />
          <ScoreBar label="Feasibility" value={opp.scores?.feasibility} color="#ff8c42" />
        </div>
      </div>

      {/* Expand */}
      <button onClick={() => setExpanded(!expanded)} style={{
        width: '100%', padding: '9px', background: '#14141f', border: 'none',
        borderTop: '1px solid #1e1e2e', color: '#4a4a66', fontSize: 10,
        fontFamily: 'Space Mono,monospace', textTransform: 'uppercase', letterSpacing: '0.08em',
        display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6, transition: 'color 0.2s',
      }}
        onMouseEnter={e => e.currentTarget.style.color = '#8888aa'}
        onMouseLeave={e => e.currentTarget.style.color = '#4a4a66'}
      >
        {expanded ? '↑ collapse' : '↓ full detail'}
      </button>

      {expanded && (
        <div style={{ padding: 20, borderTop: '1px solid #1e1e2e', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
          {/* Pain Points */}
          <div>
            <Label>Pain Points ({opp.pain_points?.length || 0})</Label>
            {opp.pain_points?.map((pp, i) => (
              <div key={i} style={{ marginBottom: 10, padding: 10, background: '#14141f', borderRadius: 6, border: '1px solid #1e1e2e' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 3 }}>
                  <span style={{ fontSize: 12, fontWeight: 600, color: '#e8e8f0' }}>{pp.title}</span>
                  <span style={{ fontSize: 10, color: '#ff4d6d', fontFamily: 'Space Mono,monospace' }}>{pp.severity}/10</span>
                </div>
                <p style={{ fontSize: 11, color: '#8888aa' }}>{pp.description}</p>
                {pp.quotes?.[0] && (
                  <p style={{ fontSize: 11, color: '#4a4a66', fontStyle: 'italic', marginTop: 5, borderLeft: '2px solid #2a2a3e', paddingLeft: 7 }}>"{pp.quotes[0]}"</p>
                )}
              </div>
            ))}
          </div>

          <div>
            {/* Market */}
            {opp.market && (
              <div style={{ marginBottom: 16 }}>
                <Label>Market</Label>
                <Stat label="TAM" value={opp.market.tam_estimate} />
                <Stat label="WTP" value={opp.market.willingness_to_pay} />
                <div style={{ marginTop: 6 }}>{opp.market.target_segments?.map((s, i) => <Tag key={i}>{s}</Tag>)}</div>
              </div>
            )}

            {/* Competitors */}
            {opp.competitors?.length > 0 && (
              <div style={{ marginBottom: 16 }}>
                <Label>Competitors</Label>
                {opp.competitors.map((c, i) => (
                  <div key={i} style={{ marginBottom: 6 }}>
                    <span style={{ fontSize: 12, color: '#e8e8f0', fontWeight: 600 }}>{c.name}</span>
                    <span style={{ marginLeft: 8, fontSize: 10, color: '#4d9fff', fontFamily: 'Space Mono,monospace' }}>{c.market_position}</span>
                    {c.weaknesses?.slice(0,2).map((w, j) => (
                      <div key={j} style={{ fontSize: 11, color: '#8888aa', marginTop: 2 }}>• {w}</div>
                    ))}
                  </div>
                ))}
              </div>
            )}

            {/* MVP */}
            {opp.mvp && (
              <div style={{ marginBottom: 16 }}>
                <Label>MVP</Label>
                <div style={{ fontSize: 12, fontWeight: 600, color: '#00e5a0', marginBottom: 4 }}>{opp.mvp.title}</div>
                <div style={{ fontSize: 11, color: '#8888aa', marginBottom: 6 }}>{opp.mvp.description}</div>
                <Stat label="Timeline" value={opp.mvp.time_to_mvp} />
                <div style={{ marginTop: 5 }}>{opp.mvp.tech_stack?.map((t, i) => <Tag key={i}>{t}</Tag>)}</div>
              </div>
            )}

            {/* Risks */}
            {opp.risks?.risks?.length > 0 && (
              <div>
                <Label>🐻 Bear Case</Label>
                {opp.risks.risks.map((r, i) => (
                  <div key={i} style={{ fontSize: 11, color: '#ff4d6d', marginBottom: 3 }}>⚠ {r}</div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

function Label({ children }) {
  return <div style={{ fontSize: 10, color: '#4a4a66', fontFamily: 'Space Mono,monospace', textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: 8, fontWeight: 700 }}>{children}</div>
}
function Stat({ label, value }) {
  return (
    <div style={{ display: 'flex', gap: 8, marginBottom: 4 }}>
      <span style={{ fontSize: 10, color: '#4a4a66', fontFamily: 'Space Mono,monospace', minWidth: 48 }}>{label}</span>
      <span style={{ fontSize: 11, color: '#e8e8f0' }}>{value}</span>
    </div>
  )
}
