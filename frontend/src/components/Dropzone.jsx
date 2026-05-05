import { useCallback, useRef, useState } from 'react'
import { motion } from 'framer-motion'

export default function Dropzone({ onFile }) {
  const inputRef = useRef(null)
  const [isOver, setIsOver] = useState(false)

  const onPick = useCallback(() => inputRef.current?.click(), [])
  const onChange = useCallback(
    (e) => {
      const file = e.target.files?.[0]
      if (file) onFile(file)
    },
    [onFile],
  )

  const onDrop = useCallback(
    (e) => {
      e.preventDefault()
      setIsOver(false)
      const file = e.dataTransfer.files?.[0]
      if (file) onFile(file)
    },
    [onFile],
  )

  return (
    <motion.div
      onClick={onPick}
      onDragOver={(e) => {
        e.preventDefault()
        setIsOver(true)
      }}
      onDragLeave={() => setIsOver(false)}
      onDrop={onDrop}
      whileHover={{ scale: 1.01 }}
      className={[
        'cursor-pointer rounded-3xl border p-8 text-left shadow-xl transition',
        isOver
          ? 'border-cyan-400/40 bg-cyan-400/10 shadow-cyan-400/10'
          : 'border-white/10 bg-white/5 hover:bg-white/7',
      ].join(' ')}
    >
      <input
        ref={inputRef}
        type="file"
        accept="video/*"
        className="hidden"
        onChange={onChange}
      />
      <div className="flex items-start justify-between gap-6">
        <div>
          <div className="text-lg font-semibold">Upload a lecture video</div>
          <div className="mt-1 text-sm text-zinc-300">
            Drag & drop a file here, or click to browse. Best results with 45–60 minute lectures.
          </div>
          <div className="mt-4 text-xs text-zinc-400">
            Output: 3–5 clips • 9:16 + 16:9 • titles/descriptions/hashtags
          </div>
        </div>
        <div className="hidden shrink-0 sm:block">
          <div className="rounded-2xl bg-gradient-to-br from-fuchsia-500/25 to-cyan-400/20 px-4 py-3 text-xs text-zinc-200">
            Tips
            <div className="mt-2 text-zinc-300">
              Clear audio improves transcription and clip quality.
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  )
}

