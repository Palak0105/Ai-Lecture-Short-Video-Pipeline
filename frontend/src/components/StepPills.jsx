const STEP_LABELS = {
  upload: 'Upload',
  transcribe: 'Transcribing',
  detect_clips: 'Detecting clips',
  process_videos: 'Processing videos',
  generate_metadata: 'Generating metadata',
  finalize: 'Finalizing',
}

export default function StepPills({ currentStep }) {
  const steps = Object.keys(STEP_LABELS)
  const idx = Math.max(0, steps.indexOf(currentStep))
  return (
    <div className="flex flex-wrap gap-2">
      {steps.map((s, i) => (
        <div
          key={s}
          className={[
            'rounded-full border px-3 py-1 text-xs',
            i < idx
              ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-200'
              : i === idx
                ? 'border-fuchsia-500/30 bg-fuchsia-500/10 text-fuchsia-200'
                : 'border-white/10 bg-white/5 text-zinc-400',
          ].join(' ')}
        >
          {STEP_LABELS[s]}
        </div>
      ))}
    </div>
  )
}

