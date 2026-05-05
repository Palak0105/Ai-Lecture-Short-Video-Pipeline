import { useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { motion } from 'framer-motion'

import ProgressBar from '../components/ProgressBar.jsx'
import StepPills from '../components/StepPills.jsx'
import { getJob } from '../services/api.js'

export default function ProcessingPage() {
  const { jobId } = useParams()
  const navigate = useNavigate()
  const [status, setStatus] = useState(null)
  const [error, setError] = useState(null)
  const timerRef = useRef(null)

  useEffect(() => {
    let stopped = false
    async function tick() {
      try {
        const data = await getJob(jobId)
        if (stopped) return
        setStatus(data.status)
        setError(null)
        if (data.status?.state === 'succeeded') {
          navigate(`/results/${jobId}`, { replace: true })
        }
      } catch (e) {
        if (stopped) return
        setError(e?.message || 'Failed to load job status')
      }
    }
    tick()
    timerRef.current = setInterval(tick, 1500)
    return () => {
      stopped = true
      if (timerRef.current) clearInterval(timerRef.current)
    }
  }, [jobId, navigate])

  const step = status?.step || 'upload'
  const progress = status?.progress ?? 0

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <div className="text-xs text-zinc-400">Job</div>
            <div className="font-mono text-sm text-zinc-200">{jobId}</div>
          </div>
          <div className="text-sm text-zinc-300">
            {status?.message || 'Working…'}
          </div>
        </div>

        <div className="mt-6 rounded-3xl border border-white/10 bg-white/5 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="text-lg font-semibold">Processing</div>
            <div className="text-xs text-zinc-400">
              {Math.round(progress * 100)}%
            </div>
          </div>

          <div className="mt-3">
            <ProgressBar value={progress} />
          </div>

          <div className="mt-5">
            <StepPills currentStep={step} />
          </div>

          {status?.state === 'failed' && (
            <div className="mt-5 rounded-2xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-200">
              <div className="font-semibold">Pipeline failed</div>
              <div className="mt-1 font-mono text-xs text-red-100/80">
                {status?.error || 'Unknown error'}
              </div>
            </div>
          )}

          {error && (
            <div className="mt-5 text-sm text-red-300">{error}</div>
          )}
        </div>
      </motion.div>
    </div>
  )
}

