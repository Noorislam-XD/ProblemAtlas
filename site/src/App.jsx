import React, { useState } from 'react'
import { useDataset, useFiltered } from './hooks/useDataset.js'
import OpportunityCard from './components/OpportunityCard.jsx'

const CATEGORIES = ['all','developer-tools','productivity','ai','fintech','saas','health','education','other']
const SORT_OPTIONS = [
  { value: 'score',    label: 'Top Score' },
  { value: 'trend',    label: 'Trending' },
  { value: 'market',   label: 'Market Size' },
  { value: 'severity', label: 'Severity' },
  { value: 'newest',   label: 'Newest' },
]
const CAT_COLORS = {
  'developer-tools': '#4d9fff', productivity: '#00e5a0', ai: '#a855f7',
  fintech: '#ffd60a', saas: '#ff8c42', health: '#ff4d6d', education: '#00e5a0', other: '#8888aa',
}

export default function App() {
  const { opportunities, meta, categories, loading, error } = useDataset()
  const [search, setSearch]     = useState('')
  const [category, setCategory] = useState('all')
  const [sortBy, setSortBy]     = useState('score')
  const [minScore, setMinScore] = useState(0)

  const filtered = useFiltered(opportunities, { search, category, sortBy, minScore })

  return (
    <div style={{ minHeight: '100vh', background: '#0a0a0f' }}>

      {/* Nav */}
      <nav style={{ padding: '14px 32px', borderBottom: '1px solid #1e1e2e', display: 'flex', alignItems: 'center', justifyContent: 'space-between', position: 'sticky', top: 0, background: '#0a0a0f', zIndex: 100 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ fontSize: 20 }}>🗺</span>
          <span style={{ fontFamily: 'Syne,sans-serif', fontWeight: 800, fontSize: 18, letterSpacing: '-0.02em' }}>
            Problem<span style={{ color: '#ff4d6d' }}>Atlas</span>
          </span>
          <span style={{ padding: '2px 8px', background: '#14141f', border: '1px solid #2a2a3e', borderRadius: 4, fontSize: 10, color: '#4a4a66', fontFamily: 'Space Mono,monospace' }}>
            open dataset
          </span>
        </div>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          {meta && (
            <span style={{ fontSize: 11, color: '#4a4a66', fontFamily: 'Space Mono,monospace' }}>
              {meta.total_opportunities} opportunities · {meta.total_contributors} contributors
            </span>
          )}
          <a href="https://github.com/your-org/problematics" target="_blank" rel="noopener" style={{
            padding: '6px 14px', background: '#14141f', border: '1px solid #2a2a3e', borderRadius: 6,
            color: '#8888aa', fontSize: 12, fontFamily: 'Space Mono,monospace', display: 'flex', alignItems: 'center', gap: 6,
          }}>
            ★ Contribute
          </a>
        </div>
      </nav>

      {/* Hero */}
      <div style={{ padding: '48px 32px 32px', maxWidth: 900, margin: '0 auto', textAlign: 'center' }}>
        <h1 style={{ fontFamily: 'Syne,sans-serif', fontSize: 'clamp(28px,5vw,48px)', fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1.1, marginBottom: 12 }}>
          Map of the world's <span style={{ color: '#ff4d6d' }}>unmet needs</span>
        </h1>
        <p style={{ fontSize: 15, color: '#8888aa', maxWidth: 520, margin: '0 auto 8px' }}>
          Community-built dataset of startup opportunities discovered from real internet complaints.
          Every entry contributed via PR. No central server. No cost.
        </p>
        <div style={{ display: 'flex', gap: 16, justifyContent: 'center', marginTop: 16, flexWrap: 'wrap' }}>
          {meta && Object.entries(categories).slice(0, 4).map(([cat, stats]) => (
            <div key={cat} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 11, color: '#4a4a66', fontFamily: 'Space Mono,monospace' }}>
              <div style={{ width: 6, height: 6, borderRadius: '50%', background: CAT_COLORS[cat] || '#8888aa' }} />
              {cat} ({stats.count})
            </div>
          ))}
        </div>
      </div>

      <main style={{ maxWidth: 900, margin: '0 auto', padding: '0 24px 60px' }}>

        {/* Filters */}
        <div style={{ background: '#0f0f18', border: '1px solid #1e1e2e', borderRadius: 10, padding: 16, marginBottom: 24 }}>
          {/* Search */}
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search opportunities, pain points, keywords..."
            style={{
              width: '100%', padding: '10px 14px', background: '#14141f',
              border: '1px solid #1e1e2e', borderRadius: 7, color: '#e8e8f0',
              fontSize: 13, fontFamily: 'Space Mono,monospace', marginBottom: 12,
            }}
          />

          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
            {/* Category pills */}
            <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', flex: 1 }}>
              {CATEGORIES.map(cat => {
                const active = category === cat
                const color = CAT_COLORS[cat] || '#8888aa'
                return (
                  <button key={cat} onClick={() => setCategory(cat)} style={{
                    padding: '4px 10px', borderRadius: 5, border: `1px solid ${active ? color + '66' : '#1e1e2e'}`,
                    background: active ? `${color}18` : 'transparent', color: active ? color : '#8888aa',
                    fontSize: 11, fontFamily: 'Space Mono,monospace', transition: 'all 0.15s',
                  }}>
                    {cat}
                  </button>
                )
              })}
            </div>

            {/* Sort */}
            <select value={sortBy} onChange={e => setSortBy(e.target.value)} style={{
              padding: '5px 10px', background: '#14141f', border: '1px solid #2a2a3e',
              borderRadius: 6, color: '#8888aa', fontSize: 11, fontFamily: 'Space Mono,monospace',
            }}>
              {SORT_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
            </select>

            {/* Min score */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              <span style={{ fontSize: 10, color: '#4a4a66', fontFamily: 'Space Mono,monospace', whiteSpace: 'nowrap' }}>min score</span>
              <input type="range" min={0} max={9} step={0.5} value={minScore}
                onChange={e => setMinScore(Number(e.target.value))}
                style={{ width: 70, accentColor: '#ff4d6d' }}
              />
              <span style={{ fontSize: 10, color: '#ff4d6d', fontFamily: 'Space Mono,monospace', minWidth: 20 }}>{minScore}</span>
            </div>
          </div>
        </div>

        {/* Results header */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14 }}>
          <span style={{ fontSize: 12, color: '#4a4a66', fontFamily: 'Space Mono,monospace' }}>
            {loading ? 'Loading...' : `${filtered.length} opportunities`}
            {search && ` matching "${search}"`}
          </span>
          {!loading && (
            <a href="https://github.com/your-org/problematics/blob/main/CONTRIBUTING.md"
              target="_blank" rel="noopener"
              style={{ fontSize: 11, color: '#ff4d6d', fontFamily: 'Space Mono,monospace' }}>
              + Add yours →
            </a>
          )}
        </div>

        {/* Loading skeletons */}
        {loading && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {[160, 140, 180].map((h, i) => (
              <div key={i} className="skeleton" style={{ height: h, borderRadius: 10 }} />
            ))}
          </div>
        )}

        {/* Error */}
        {error && (
          <div style={{ padding: 20, background: '#1a000a', border: '1px solid #ff4d6d44', borderRadius: 8, color: '#ff4d6d', fontSize: 13, fontFamily: 'Space Mono,monospace', textAlign: 'center' }}>
            <div style={{ marginBottom: 8 }}>⚠ Could not load dataset</div>
            <div style={{ fontSize: 11, color: '#ff4d6d88' }}>
              If running locally, run <code>python pipeline/build_index.py</code> first to generate the index files.
            </div>
          </div>
        )}

        {/* Empty state */}
        {!loading && !error && filtered.length === 0 && (
          <div style={{ textAlign: 'center', padding: '60px 20px', color: '#4a4a66' }}>
            <div style={{ fontSize: 32, marginBottom: 12 }}>🗺</div>
            <div style={{ fontFamily: 'Syne,sans-serif', fontSize: 16, marginBottom: 8 }}>No opportunities found</div>
            <div style={{ fontSize: 12, fontFamily: 'Space Mono,monospace' }}>
              {search ? 'Try a different search term' : 'Contribute the first one →'}
            </div>
          </div>
        )}

        {/* Cards */}
        {!loading && !error && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {filtered.map((opp, i) => (
              <OpportunityCard key={opp.id || i} opp={opp} rank={i} />
            ))}
          </div>
        )}

        {/* Footer */}
        {!loading && filtered.length > 0 && (
          <div style={{ textAlign: 'center', marginTop: 48, padding: '24px 0', borderTop: '1px solid #1e1e2e' }}>
            <p style={{ fontSize: 12, color: '#4a4a66', fontFamily: 'Space Mono,monospace', marginBottom: 12 }}>
              {meta?.total_files || 0} files · {meta?.total_contributors || 0} contributors · dataset grows with every PR
            </p>
            <a href="https://github.com/your-org/problematics" target="_blank" rel="noopener"
              style={{ fontSize: 12, color: '#ff4d6d', fontFamily: 'Space Mono,monospace' }}>
              github.com/your-org/problematics →
            </a>
          </div>
        )}
      </main>
    </div>
  )
}
