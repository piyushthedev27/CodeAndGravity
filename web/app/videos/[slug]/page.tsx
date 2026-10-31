import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { JsonLd } from '@/components/json-ld';
import { SimFrame } from '@/components/sim-frame';
import { VideoList } from '@/components/video-row';
import { copyFor } from '@/lib/content';
import { SITE } from '@/lib/site';
import { getVideo, getVideos, topicOf } from '@/lib/videos';

export const generateStaticParams = () => getVideos().map(v => ({ slug: v.slug }));

export async function generateMetadata(props: PageProps<'/videos/[slug]'>): Promise<Metadata> {
  const v = getVideo((await props.params).slug); if (!v) return {};
  const c = copyFor(v);
  return { title: v.seoTitle.replace(/\s*\p{Extended_Pictographic}+\s*$/u, ''), description: v.kind === 'song' ? c.answer.replace(/ The answer is .*$/, ' Can you name it?') : c.answer,
    alternates: { canonical: `/videos/${v.slug}` } };
}

export default async function VideoPage(props: PageProps<'/videos/[slug]'>) {
  const v = getVideo((await props.params).slug); if (!v) notFound();
  const c = copyFor(v), topic = topicOf(v), url = `${SITE.url}/videos/${v.slug}`, isSong = v.kind === 'song';
  const related = getVideos().filter(o => o.slug !== v.slug && topicOf(o) === topic).slice(0, 4);
  return (
    <article className="mx-auto grid w-full max-w-6xl gap-12 px-5 pb-24 pt-8 md:grid-cols-[1fr_340px]">
      <JsonLd data={{ '@context': 'https://schema.org', '@graph': [
        { '@type': 'BreadcrumbList', itemListElement: [['Home', SITE.url], [topic.name, `${SITE.url}/topics/${topic.slug}`], [v.title, url]].map(([name, item], i) => ({ '@type': 'ListItem', position: i + 1, name, item })) },
        { '@type': 'FAQPage', mainEntity: c.faq.map(f => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) },
        ...(v.ytId ? [{ '@type': 'VideoObject', name: v.seoTitle, description: c.answer, thumbnailUrl: `https://i.ytimg.com/vi/${v.ytId}/hqdefault.jpg`,
          uploadDate: v.date, duration: `PT${Math.round(v.duration)}S`, embedUrl: `https://www.youtube.com/embed/${v.ytId}`, contentUrl: `https://www.youtube.com/shorts/${v.ytId}` }] : []),
      ] }} />
      <div>
        <nav className="font-mono text-xs uppercase tracking-widest text-muted-foreground">
          <Link href="/videos" className="hover:text-mint">Videos</Link> / <Link href={`/topics/${topic.slug}`} className="hover:text-mint">{topic.name}</Link>
        </nav>
        <h1 className="mt-4 font-display text-5xl uppercase leading-[0.95] sm:text-6xl">{v.title}</h1>
        <p className="mt-5 text-xl leading-snug">{isSong ? c.answer.replace(/ The answer is .*$/, ' Can you name it?') : c.answer}</p>
        {isSong && (
          <details className="mt-5 border border-border p-4">
            <summary className="cursor-pointer font-mono text-xs uppercase tracking-widest text-pink">Show the answer</summary>
            <p className="mt-3 font-display text-3xl uppercase">{String(v.params.banner)}</p>
          </details>
        )}
        {v.ytId && <iframe src={`https://www.youtube.com/embed/${v.ytId}`} title={v.seoTitle} loading="lazy" allow="encrypted-media; picture-in-picture" allowFullScreen
          className="mt-8 aspect-[9/16] w-full max-w-[280px] border-0 ring-1 ring-border" />}
        <h2 className="mt-10 font-display text-2xl uppercase">How it works</h2>
        <p className="mt-2 max-w-prose text-muted-foreground">{c.how}</p>
        <h2 className="mt-10 font-display text-2xl uppercase">Questions</h2>
        <dl className="mt-3 divide-y divide-border border-y border-border">
          {c.faq.map(f => <div key={f.q} className="py-4"><dt className="font-medium">{f.q}</dt><dd className="mt-1 text-muted-foreground">{f.a}</dd></div>)}
        </dl>
        <div className="mt-8 flex flex-wrap gap-3 font-mono text-xs uppercase tracking-widest">
          {v.ytId && <a href={`https://www.youtube.com/shorts/${v.ytId}`} className="border border-mint px-4 py-3 text-mint hover:bg-mint hover:text-ink">Watch on YouTube →</a>}
          <Link href={`/play?spec=${v.spec}`} className="border border-border px-4 py-3 hover:border-mint hover:text-mint">Change it yourself</Link>
          <a href={SITE.subscribe} className="bg-mint px-4 py-3 text-ink hover:opacity-90">Subscribe for a new loop every day</a>
        </div>
      </div>
      <aside className="md:sticky md:top-6 md:self-start">
        <div className="overflow-hidden rounded-sm ring-1 ring-mint/30"><SimFrame spec={v.spec} /></div>
        <p className="mt-2 font-mono text-[11px] uppercase tracking-widest text-muted-foreground">Live simulation · same run as the video</p>
      </aside>
      <section className="md:col-span-2">
        <h2 className="mb-4 font-display text-2xl uppercase">More like this</h2>
        <VideoList videos={related} />
      </section>
    </article>
  );
}
