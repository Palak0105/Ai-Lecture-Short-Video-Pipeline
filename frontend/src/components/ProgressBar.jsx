export default function ProgressBar({ value = 0 }) {
  const pct = Math.max(0, Math.min(1, value)) * 100
  return (
    <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
      <div
        className="h-full rounded-full bg-gradient-to-r from-fuchsia-500 to-cyan-400 transition-all"
        style={{ width: `${pct}%` }}
      />
    </div>
  )
}

