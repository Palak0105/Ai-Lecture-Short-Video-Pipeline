import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'

import Dropzone from '../components/Dropzone.jsx'
import ProgressBar from '../components/ProgressBar.jsx'
import { createJob } from '../services/api.js'

export default function UploadPage() {
  const navigate = useNavigate()
  const [file, setFile] = useState(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState(null)

  const prettySize = useMemo(() => {
    if (!file) return null
    const mb = file.size / (1024 * 1024)
    return `${mb.toFixed(1)} MB`
  }, [file])

  async function start() {
    if (!file || isUploading) return
    setError(null)
    setIsUploading(true)
    setUploadProgress(0)
    try {
      const data = await createJob(file, {
        onUploadProgress: (p) => setUploadProgress(p),
      })
      const jobId = data.job_id
      navigate(`/processing/${jobId}`)
    } catch (e) {
      setError(e?.message || 'Upload failed')
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <div>
          <motion.h1
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-balance text-3xl font-semibold tracking-tight sm:text-4xl"
          >
            AI Lecture → Short-Video Pipeline
          </motion.h1>
          <div className="mt-2 text-zinc-300">
            Upload a long lecture, and get ready-to-post clips in both vertical and horizontal formats.
          </div>

          <div className="mt-6">
            <Dropzone onFile={setFile} />
          </div>

          {file && (
            <div className="mt-4 rounded-2xl border border-white/10 bg-white/5 p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="text-sm font-medium">{file.name}</div>
                  <div className="text-xs text-zinc-400">{prettySize}</div>
                </div>
                <button
                  onClick={start}
                  disabled={isUploading}
                  className="rounded-xl bg-gradient-to-r from-fuchsia-500 to-cyan-400 px-4 py-2 text-sm font-semibold text-zinc-950 shadow-lg shadow-fuchsia-500/20 transition hover:brightness-110 disabled:opacity-50"
                >
                  {isUploading ? 'Uploading…' : 'Start processing'}
                </button>
              </div>
              {isUploading && (
                <div className="mt-3">
                  <ProgressBar value={uploadProgress} />
                  <div className="mt-1 text-xs text-zinc-400">
                    Uploading… {Math.round(uploadProgress * 100)}%
                  </div>
                </div>
              )}
              {error && <div className="mt-3 text-sm text-red-300">{error}</div>}
            </div>
          )}
        </div>

        <div className="rounded-3xl border border-white/10 bg-white/5 p-6">
          <div className="text-sm font-semibold">What happens next</div>
          <ul className="mt-3 space-y-2 text-sm text-zinc-300">
            <li className="flex gap-2">
              <span className="mt-1 h-1.5 w-1.5 rounded-full bg-fuchsia-400" />
              Transcribe the lecture
            </li>
            <li className="flex gap-2">
              <span className="mt-1 h-1.5 w-1.5 rounded-full bg-fuchsia-400" />
              Pick 3–5 high-engagement clips
            </li>
            <li className="flex gap-2">
              <span className="mt-1 h-1.5 w-1.5 rounded-full bg-fuchsia-400" />
              Cut + format (9:16 + 16:9)
            </li>
            <li className="flex gap-2">
              <span className="mt-1 h-1.5 w-1.5 rounded-full bg-fuchsia-400" />
              Generate title, description, hashtags
            </li>
          </ul>

          <div className="mt-6 rounded-2xl border border-white/10 bg-zinc-950/40 p-4 text-xs text-zinc-400">
            Transcription currently runs in <span className="text-zinc-200">mock mode</span> for lightweight local setup.
          </div>
        </div>
      </div>
    </div>
  )
}

