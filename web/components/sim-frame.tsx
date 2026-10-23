'use client';
import { useEffect, useRef, useState } from 'react';

// Live simulation. Loads only while on screen (Core Web Vitals + battery), unmounts when scrolled away.
export function SimFrame({ spec, query = '', className = '' }: { spec: string; query?: string; className?: string }) {
  const box = useRef<HTMLDivElement>(null);
  const [on, setOn] = useState(false);
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => setOn(e.isIntersecting), { threshold: 0.25 });
    if (box.current) io.observe(box.current);
    return () => io.disconnect();
  }, []);
  return (
    <div ref={box} className={`relative aspect-9/16 bg-ink ${className}`}>
      {on && <iframe key={query} src={`/sim/embed.html?spec=${spec}${query}`} title="Live physics simulation" className="absolute inset-0 h-full w-full border-0" />}
      <span className="pointer-events-none absolute bottom-2 left-1/2 -translate-x-1/2 font-mono text-[10px] uppercase tracking-[0.2em] text-white/50">tap for sound</span>
    </div>
  );
}
