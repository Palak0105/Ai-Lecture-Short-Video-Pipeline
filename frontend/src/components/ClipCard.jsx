import { motion } from 'framer-motion'
import { assetUrl } from '../services/api.js'

function DownloadButton({ href, label }) {
  return (
    <a
      href={href}
      download
      className="inline-flex items-center justify-center rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-xs font-semibold text-zinc-100 transition hover:bg-white/10"
    >
      {label}
    </a>
  )
}

export default function ClipCard({ jobId, clip }) {
  const v = assetUrl(jobId, clip.assets?.vertical)
  const h = assetUrl(jobId, clip.assets?.horizontal)
  const thumb = assetUrl(jobId, clip.assets?.thumbnail)
  const start = clip.plan?.start
  const end = clip.plan?.end
  const title = clip.plan?.title
  const description = clip.plan?.description

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="overflow-hidden rounded-3xl border border-white/10 bg-white/5 shadow-xl shadow-black/20"
    >
      <div className="grid gap-4 p-5 lg:grid-cols-[360px_1fr]">
        <div className="space-y-3">
          <div className="aspect-[9/16] w-full overflow-hidden rounded-2xl border border-white/10 bg-black">
            {v ? (
              <video
                className="h-full w-full object-cover"
                controls
                preload="metadata"
                poster={thumb || undefined}
                src={v}
              />
            ) : (
              <div className="flex h-full items-center justify-center text-xs text-zinc-400">
                Preview unavailable
              </div>
            )}
          </div>
          <div className="flex flex-wrap gap-2">
            {v && <DownloadButton href={v} label="Download 9:16" />}
            {h && <DownloadButton href={h} label="Download 16:9" />}
          </div>
        </div>

        <div>
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <div className="text-lg font-semibold">{title}</div>
              <div className="mt-1 text-xs text-zinc-400">
                {start} → {end}
              </div>
              {description ? (
                <div className="mt-2 max-w-2xl text-sm text-zinc-300">{description}</div>
              ) : null}
            </div>
            {clip.plan?.score != null && (
              <div className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-zinc-200">
                Score: {Math.round(clip.plan.score * 100)}%
              </div>
            )}
          </div>

          <div className="mt-4 rounded-2xl border border-white/10 bg-zinc-950/40 p-4">
            <div className="text-xs font-semibold text-zinc-200">Horizontal preview</div>
            <div className="mt-2 aspect-video overflow-hidden rounded-xl border border-white/10 bg-black">
              {h ? (
                <video className="h-full w-full object-cover" controls preload="metadata" src={h} />
              ) : (
                <div className="flex h-full items-center justify-center text-xs text-zinc-400">
                  Preview unavailable
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  )
}

