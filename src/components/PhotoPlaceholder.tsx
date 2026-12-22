/** Stands in until `photo` is set in the config. */
export function PhotoPlaceholder() {
  return (
    <div className="grid size-full place-items-center bg-linear-160 from-[#8a4a3c] via-[#c98a5e] to-[#f0cf9c] text-center text-white">
      <svg viewBox="0 0 200 280" className="absolute inset-0 size-full" aria-hidden>
        <circle cx="140" cy="76" r="34" fill="#ffe9dc" opacity=".55" />
        <path d="M-10 214c44-38 82-30 112-12s66 8 108-22v110H-10z" fill="#7a3f30" opacity=".55" />
        <path d="M-10 244c52-22 96-10 132-4s60-2 88-14v64H-10z" fill="#5a2b25" opacity=".6" />
      </svg>
      <p className="relative font-script text-3xl leading-tight">Your photo<br />here</p>
    </div>
  )
}
