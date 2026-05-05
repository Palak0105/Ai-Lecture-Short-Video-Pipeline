import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'

import ClipCard from '../components/ClipCard.jsx'
import { getJob } from '../services/api.js'

export default function ResultsPage() {
  const { jobId } = useParams()
  const [status, setStatus] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    let stopped = false
    async function load() {
      try {
        const data = await getJob(jobId)
        if (stopped) return
        setStatus(data.status)
        setError(null)
      } catch (e) {
        if (stopped) return
        setError(e?.message || 'Failed to load results')
      }
    }
    load()
    return () => {
      stopped = true
    }
  }, [jobId])

  const result = status?.result

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <div className="text-2xl font-semibold tracking-tight">Results</div>
          <div className="mt-1 text-xs text-zinc-400 font-mono">{jobId}</div>
        </div>
        <Link
          to="/"
          className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-zinc-100 transition hover:bg-white/10"
        >
          New upload
        </Link>
      </div>

      {error && <div className="mt-6 text-sm text-red-300">{error}</div>}

      {!result && !error && (
        <div className="mt-6 rounded-3xl border border-white/10 bg-white/5 p-6 text-sm text-zinc-300">
          Results are not ready yet. If you refresh too early, go back to the processing page.
        </div>
      )}

      {result && (
        <>
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-6 grid gap-4 md:grid-cols-2"
          >
            <div className="rounded-3xl border border-white/10 bg-white/5 p-6">
              <div className="text-sm font-semibold">Generated metadata</div>
              <div className="mt-3">
                <div className="text-xs text-zinc-400">Title</div>
                <div className="mt-1 text-sm text-zinc-100">{result.metadata?.video_title}</div>
              </div>
              <div className="mt-4">
                <div className="text-xs text-zinc-400">Description</div>
                <div className="mt-1 whitespace-pre-wrap text-sm text-zinc-200/90">
                  {result.metadata?.description}
                </div>
              </div>
              <div className="mt-4">
                <div className="text-xs text-zinc-400">Hashtags</div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {(result.metadata?.hashtags || []).map((h) => (
                    <span
                      key={h}
                      className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-zinc-200"
                    >
                      {h}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="rounded-3xl border border-white/10 bg-white/5 p-6">
              <div className="text-sm font-semibold">Transcript (truncated)</div>
              <div className="mt-3 max-h-[420px] overflow-auto rounded-2xl border border-white/10 bg-zinc-950/40 p-4 text-xs leading-relaxed text-zinc-300">
                {(result.transcript_text || '').slice(0, 6000)}
                {(result.transcript_text || '').length > 6000 ? '…' : ''}
              </div>
            </div>
          </motion.div>

          <div className="mt-8 space-y-5">
            {(result.clips || []).map((clip, idx) => (
              <ClipCard key={idx} jobId={jobId} clip={clip} />
            ))}
          </div>
        </>
      )}
    </div>
  )
}

