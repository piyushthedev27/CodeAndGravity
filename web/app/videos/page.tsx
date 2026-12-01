import type { Metadata } from 'next';
import Link from 'next/link';
import { VideoList } from '@/components/video-row';
import { getVideos, newest, TOPICS } from '@/lib/videos';

export const metadata: Metadata = {
  title: 'All satisfying ball physics videos',
  description: 'Watch every Code and Gravity video: guess the flag, colour battles, dominoes, pendulum waves, ball escapes, plinko and guess-the-song games.',
  alternates: { canonical: '/videos' },
};

export default function Videos() {
  return (
    <div className="mx-auto w-full max-w-6xl px-5 pb-24 pt-8">
      <h1 className="font-display text-6xl uppercase">All loops</h1>
      <p className="mt-3 max-w-xl text-muted-foreground">Every video we have made, newest first. Open one to watch it and see how it works.</p>
      <div className="mt-6 flex flex-wrap gap-3 font-mono text-xs uppercase tracking-widest">
        {TOPICS.map(t => <Link key={t.slug} href={`/topics/${t.slug}`} className="border border-border px-3 py-2 hover:border-mint hover:text-mint">{t.name}</Link>)}
      </div>
      <div className="mt-10"><VideoList videos={newest(getVideos())} /></div>
    </div>
  );
}
