// The logo: a ring with a gap, and a ball escaping through it.
export function RingMark({ className = '', size = 32 }: { className?: string; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" fill="none" className={className} aria-hidden>
      <path d="M16 4a12 12 0 1 0 12 12" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
      <circle cx="26" cy="6" r="3" fill="currentColor" />
    </svg>
  );
}
