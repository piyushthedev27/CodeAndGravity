import Link from 'next/link';
import { Hero } from '@/components/hero';
import { VideoList } from '@/components/video-row';
import { getVideos, TOPICS } from '@/lib/videos';

export default function Home() {
  const videos = getVideos();
  return (
    <>
      <Hero spec="v1/01_escape_five_rings" stats={[[String(videos.length), 'videos'], [String(TOPICS.length), 'game types'], ['60 Hz', 'physics']]} />
      <section className="mx-auto w-full max-w-6xl px-5 pb-24">
        <div className="mb-6 flex items-baseline justify-between">
          <h2 className="font-display text-3xl uppercase">Latest loops</h2>
          <Link href="/videos" className="font-mono text-xs uppercase tracking-widest text-mint">All videos →</Link>
        </div>
        <VideoList videos={[...videos].reverse().slice(0, 6)} />
      </section>
    </>
  );
}
