import type { Metadata } from 'next';
import Link from 'next/link';
import { VideoList } from '@/components/video-row';
import { getVideos, TOPICS } from '@/lib/videos';

export const metadata: Metadata = {
  title: 'All satisfying ball physics videos',
  description: 'Every Code and Gravity simulation: ball escape challenges, plinko and Galton board, growing and speeding balls, and guess-the-song games. Watch or play each one.',
  alternates: { canonical: '/videos' },
};

export default function Videos() {
  return (
    <div className="mx-auto w-full max-w-6xl px-5 pb-24 pt-8">
      <h1 className="font-display text-6xl uppercase">All loops</h1>
      <p className="mt-3 max-w-xl text-muted-foreground">Every simulation we have made. Open one to play it live and see how it works.</p>
      <div className="mt-6 flex flex-wrap gap-3 font-mono text-xs uppercase tracking-widest">
        {TOPICS.map(t => <Link key={t.slug} href={`/topics/${t.slug}`} className="border border-border px-3 py-2 hover:border-mint hover:text-mint">{t.name}</Link>)}
      </div>
      <div className="mt-10"><VideoList videos={getVideos()} /></div>
    </div>
  );
}
