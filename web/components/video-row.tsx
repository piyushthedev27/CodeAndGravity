import Link from 'next/link';
import { topicOf, type Video } from '@/lib/videos';

const COLOR: Record<string, string> = { mint: 'text-mint', sky: 'text-sky', pink: 'text-pink', gold: 'text-gold', violet: 'text-violet' };
export function VideoList({ videos }: { videos: Video[] }) {
  return (
    <ul className="divide-y divide-border border-y border-border">
      {videos.map(v => (
        <li key={v.id}>
          <Link href={`/videos/${v.slug}`} className="group grid grid-cols-[2.5rem_1fr_auto] items-baseline gap-4 py-4">
            <span className="font-mono text-sm text-muted-foreground">{v.id}</span>
            <span>
              <span className="block text-lg group-hover:text-mint">{v.seoTitle}</span>
              <span className={`font-mono text-[11px] uppercase tracking-widest ${COLOR[topicOf(v).accent]}`}>{topicOf(v).name}</span>
            </span>
            <span className="font-mono text-sm text-muted-foreground">{Math.round(v.duration)}s</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
