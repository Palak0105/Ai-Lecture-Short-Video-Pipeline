import { Link, NavLink } from 'react-router-dom'

function NavItem({ to, children }) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        [
          'rounded-full px-3 py-1 text-sm transition',
          isActive ? 'bg-white/10 text-white' : 'text-zinc-300 hover:text-white',
        ].join(' ')
      }
    >
      {children}
    </NavLink>
  )
}

export default function NavBar() {
  return (
    <header className="sticky top-0 z-20 border-b border-white/10 bg-zinc-950/70 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link to="/" className="flex items-center gap-2">
          <div className="h-8 w-8 rounded-xl bg-gradient-to-br from-fuchsia-500 to-cyan-400 shadow-lg shadow-fuchsia-500/20" />
          <div className="leading-tight">
            <div className="text-sm font-semibold">AI Clip Pipeline</div>
            <div className="text-xs text-zinc-400">Lecture → Shorts</div>
          </div>
        </Link>
        <nav className="flex items-center gap-1">
          <NavItem to="/">Upload</NavItem>
        </nav>
      </div>
    </header>
  )
}

