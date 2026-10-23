'use client';
import { motion, useScroll, useTransform } from 'motion/react';
import { SimFrame } from '@/components/sim-frame';

const WORDS = ['Will', 'the', 'ball', 'escape?'];

export function Hero({ spec, stats }: { spec: string; stats: string[][] }) {
  const { scrollY } = useScroll();
  const rot = useTransform(scrollY, [0, 800], [0, 120]);   // ring turns as you scroll
  return (
    <section className="relative mx-auto grid w-full max-w-6xl items-center gap-10 px-5 pb-20 pt-6 md:grid-cols-[1.25fr_1fr]">
      <motion.svg aria-hidden style={{ rotate: rot }} viewBox="0 0 200 200" className="pointer-events-none absolute -left-40 top-10 -z-10 h-[620px] w-[620px] text-mint/15">
        <path d="M100 8a92 92 0 1 0 92 92" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </motion.svg>
      <div>
        <p className="mb-4 font-mono text-xs uppercase tracking-[0.25em] text-mint">Loop physics · made with code</p>
        <h1 className="font-display text-[clamp(3.5rem,11vw,8.5rem)] uppercase leading-[0.9]">
          {WORDS.map((w, i) => (
            <motion.span key={w} initial={{ y: 40, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ delay: i * 0.08, duration: 0.35, ease: 'easeOut' }}
              className={`mr-[0.25em] inline-block ${i === 3 ? 'text-mint' : ''}`}>{w}</motion.span>
          ))}
        </h1>
        <p className="mt-6 max-w-md text-lg text-muted-foreground">
          Real physics, a melody on every bounce, and a payoff you can&apos;t look away from. Watch the live loop. Tap it for sound.
        </p>
        <dl className="mt-8 flex gap-8 font-mono">
          {stats.map(([n, l]) => (
            <div key={l}><dt className="text-2xl text-gold">{n}</dt><dd className="text-[11px] uppercase tracking-widest text-muted-foreground">{l}</dd></div>
          ))}
        </dl>
      </div>
      <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.25, duration: 0.5 }}
        className="mx-auto w-full max-w-[340px] overflow-hidden rounded-sm ring-1 ring-mint/30 shadow-[0_0_80px_-20px_#7CFFCB66]">
        <SimFrame spec={spec} />
      </motion.div>
    </section>
  );
}
