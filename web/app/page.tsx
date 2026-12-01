import Link from 'next/link';
import { Hero } from '@/components/hero';
import { JsonLd } from '@/components/json-ld';
import { VideoList } from '@/components/video-row';
import { SITE } from '@/lib/site';
import { getVideos, newest, TOPICS } from '@/lib/videos';

export default function Home() {
  const videos = newest(getVideos()), latest = videos.slice(0, 12);
  const topics = TOPICS.map(t => ({ t, n: videos.filter(v => t.kinds.includes(v.kind)).length })).filter(x => x.n);
  return (
    <>
      <JsonLd data={{ '@context': 'https://schema.org', '@type': 'ItemList', name: 'Latest ball physics videos', itemListElement: latest.map((v, i) => ({ '@type': 'ListItem', position: i + 1, url: `${SITE.url}/videos/${v.slug}`, name: v.seoTitle })) }} />
      <Hero spec="v1/01_escape_five_rings" stats={[[String(videos.length), 'videos'], [String(topics.length), 'game types'], ['60 Hz', 'physics']]} />
      <section className="mx-auto w-full max-w-6xl px-5 pb-16">
        <div className="mb-6 flex items-baseline justify-between gap-4">
          <h2 className="font-display text-3xl uppercase">Latest videos</h2>
          <Link href="/videos" className="font-mono text-xs uppercase tracking-widest text-mint">All videos →</Link>
        </div>
        <VideoList videos={latest} />
      </section>
      <section className="mx-auto w-full max-w-6xl px-5 pb-24">
        <h2 className="mb-6 font-display text-3xl uppercase">Pick a game</h2>
        <ul className="grid gap-x-10 border-t border-border md:grid-cols-2">
          {topics.map(({ t, n }) => (
            <li key={t.slug} className="border-b border-border">
              <Link href={`/topics/${t.slug}`} className="group block py-4">
                <span className="flex items-baseline justify-between gap-4"><span className="font-display text-2xl uppercase group-hover:text-mint">{t.name}</span><span className="font-mono text-sm text-muted-foreground">{n}</span></span>
                <span className="mt-1 block text-muted-foreground">{t.intro}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
