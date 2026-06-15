import { useState, useEffect, useMemo } from 'react'

const BASE = import.meta.env.BASE_URL

export function useDataset() {
  const [opportunities, setOpportunities] = useState([])
  const [meta, setMeta] = useState(null)
  const [categories, setCategories] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    async function load() {
      try {
        const [indexRes, metaRes, catRes] = await Promise.all([
          fetch(`${BASE}index.json`),
          fetch(`${BASE}meta.json`),
          fetch(`${BASE}categories.json`),
        ])
        setOpportunities(await indexRes.json())
        setMeta(await metaRes.json())
        setCategories(await catRes.json())
      } catch (e) {
        setError(e.message)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  return { opportunities, meta, categories, loading, error }
}

export function useFiltered(opportunities, { search, category, sortBy, minScore }) {
  return useMemo(() => {
    let result = [...opportunities]

    if (category && category !== 'all') {
      result = result.filter(o => o.category === category)
    }
    if (minScore > 0) {
      result = result.filter(o => (o.scores?.final || 0) >= minScore)
    }
    if (search.trim()) {
      const q = search.toLowerCase()
      result = result.filter(o =>
        o.title?.toLowerCase().includes(q) ||
        o.summary?.toLowerCase().includes(q) ||
        o.pain_points?.some(pp => pp.title?.toLowerCase().includes(q))
      )
    }
    if (sortBy === 'score')     result.sort((a, b) => (b.scores?.final || 0) - (a.scores?.final || 0))
    if (sortBy === 'trend')     result.sort((a, b) => (b.scores?.trend || 0) - (a.scores?.trend || 0))
    if (sortBy === 'market')    result.sort((a, b) => (b.scores?.market || 0) - (a.scores?.market || 0))
    if (sortBy === 'severity')  result.sort((a, b) => (b.scores?.severity || 0) - (a.scores?.severity || 0))
    if (sortBy === 'newest')    result.sort((a, b) => (b._meta?.date || '').localeCompare(a._meta?.date || ''))

    return result
  }, [opportunities, search, category, sortBy, minScore])
}
