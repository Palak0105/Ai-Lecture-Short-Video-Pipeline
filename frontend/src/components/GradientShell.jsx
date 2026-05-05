export default function GradientShell({ children }) {
  return (
    <div className="min-h-screen">
      <div className="pointer-events-none fixed inset-0 opacity-70">
        <div className="absolute -top-40 left-1/2 h-[520px] w-[520px] -translate-x-1/2 rounded-full bg-fuchsia-600/30 blur-3xl" />
        <div className="absolute -bottom-44 right-10 h-[520px] w-[520px] rounded-full bg-cyan-500/20 blur-3xl" />
      </div>
      <div className="relative">{children}</div>
    </div>
  )
}

