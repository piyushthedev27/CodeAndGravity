import Link from 'next/link';
import { topicOf, type Video } from '@/lib/videos';

const COLOR: Record<string, string> = { mint: 'text-mint', sky: 'text-sky', pink: 'text-pink', gold: 'text-gold', violet: 'text-violet' };
// Posters first: the picture of each video is what people click.
export function VideoList({ videos }: { videos: Video[] }) {
  return (
    <ul className="grid grid-cols-2 gap-x-4 gap-y-8 sm:grid-cols-3 lg:grid-cols-6">
      {videos.map(v => (
        <li key={v.id}>
          <Link href={`/videos/${v.slug}`} className="group block">
            <span className="relative block aspect-9/16 overflow-hidden rounded-sm bg-card ring-1 ring-border group-hover:ring-mint group-focus-visible:ring-mint">
              {v.thumb && <img src={v.thumb} alt="" width={540} height={960} loading="lazy" className={`h-full w-full object-cover transition-transform duration-200 motion-reduce:transition-none ${v.kind === 'picture' ? 'scale-125 blur-xl' : 'group-hover:scale-105'}`} />}
              {v.kind === 'picture' && <span aria-hidden className="absolute inset-0 grid place-items-center font-display text-7xl text-foreground">?</span>}
              <span aria-hidden className="absolute bottom-2 right-2 rounded-sm bg-ink/80 px-2 py-1 font-mono text-[11px] text-foreground">▶ {Math.round(v.duration)}s</span>
            </span>
            <span className="mt-2 block leading-snug group-hover:text-mint">{v.seoTitle}</span>
            <span className={`mt-1 block font-mono text-[11px] uppercase tracking-widest ${COLOR[topicOf(v).accent]}`}>{topicOf(v).name}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
