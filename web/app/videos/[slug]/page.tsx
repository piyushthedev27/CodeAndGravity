import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { JsonLd } from '@/components/json-ld';
import { SimFrame } from '@/components/sim-frame';
import { VideoList } from '@/components/video-row';
import { copyFor } from '@/lib/content';
import { SITE } from '@/lib/site';
import { getVideo, getVideos, newest, playable, topicOf } from '@/lib/videos';

export const generateStaticParams = () => getVideos().map(v => ({ slug: v.slug }));

export async function generateMetadata(props: PageProps<'/videos/[slug]'>): Promise<Metadata> {
  const v = getVideo((await props.params).slug); if (!v) return {};
  const description = `${copyFor(v).answer} Loop Physics #${Number(v.id)}.`, url = `/videos/${v.slug}`;
  // hqdefault is the 4:3 picture every video has; link previews crop the vertical one badly
  const images = v.ytId ? [{ url: `https://i.ytimg.com/vi/${v.ytId}/hqdefault.jpg`, width: 480, height: 360, alt: v.seoTitle }] : undefined;
  return { title: v.seoTitle, description, alternates: { canonical: url },
    openGraph: { type: 'article', siteName: SITE.name, title: v.seoTitle, description, url, images, publishedTime: v.published },
    twitter: { card: 'summary_large_image', title: v.seoTitle, description, images } };
}

export default async function VideoPage(props: PageProps<'/videos/[slug]'>) {
  const v = getVideo((await props.params).slug); if (!v) notFound();
  const c = copyFor(v), topic = topicOf(v), url = `${SITE.url}/videos/${v.slug}`;
  const all = newest(getVideos()).filter(o => o.slug !== v.slug);
  const related = [...all.filter(o => topicOf(o) === topic), ...all.filter(o => topicOf(o) !== topic)].slice(0, 6);
  return (
    <article className="mx-auto grid w-full max-w-6xl content-start gap-x-12 gap-y-8 px-5 pb-24 pt-8 md:grid-cols-[1fr_340px]">
      <JsonLd data={{ '@context': 'https://schema.org', '@graph': [
        { '@type': 'BreadcrumbList', itemListElement: [['Home', SITE.url], [topic.name, `${SITE.url}/topics/${topic.slug}`], [v.seoTitle, url]].map(([name, item], i) => ({ '@type': 'ListItem', position: i + 1, name, item })) },
        { '@type': 'FAQPage', mainEntity: c.faq.map(f => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) },
        ...(v.ytId ? [{ '@type': 'VideoObject', name: v.seoTitle, description: c.answer, thumbnailUrl: [v.thumb, `https://i.ytimg.com/vi/${v.ytId}/hqdefault.jpg`],
          uploadDate: v.published, duration: `PT${Math.round(v.duration)}S`, embedUrl: `https://www.youtube.com/embed/${v.ytId}`, url }] : []),
      ] }} />
      <header className="md:col-start-1">
        <nav aria-label="Breadcrumb" className="font-mono text-xs uppercase tracking-widest text-muted-foreground">
          <Link href="/videos" className="hover:text-mint">Videos</Link> / <Link href={`/topics/${topic.slug}`} className="hover:text-mint">{topic.name}</Link>
        </nav>
        <h1 className="mt-4 font-display text-4xl uppercase leading-[0.95] sm:text-6xl">{v.seoTitle}</h1>
        <p className="mt-5 text-xl leading-snug">{c.answer}</p>
      </header>
      {/* the video comes first on phones and sits beside the title on wide screens */}
      <div className="md:col-start-2 md:row-span-2 md:row-start-1">
        {v.ytId && <iframe src={`https://www.youtube.com/embed/${v.ytId}?playsinline=1&rel=0`} title={v.seoTitle} allow="encrypted-media; picture-in-picture" allowFullScreen
          className="mx-auto aspect-9/16 w-full max-w-[340px] border-0 ring-1 ring-mint/30" />}
        <div className="mx-auto mt-3 flex max-w-[340px] flex-col gap-2 text-center font-mono text-xs uppercase tracking-widest">
          <a href={SITE.subscribe} className="bg-mint px-4 py-3 text-ink hover:opacity-90">Subscribe for a new loop every day</a>
          {v.ytId && <a href={`https://www.youtube.com/shorts/${v.ytId}`} className="border border-mint px-4 py-3 text-mint hover:bg-mint hover:text-ink">Like or comment on YouTube →</a>}
        </div>
      </div>
      <div className="md:col-start-1">
        {c.secret && (
          <details className="mb-8 border border-border p-4">
            <summary className="cursor-pointer font-mono text-xs uppercase tracking-widest text-pink">Show the answer</summary>
            <p className="mt-3 font-display text-3xl uppercase">{c.secret}</p>
          </details>
        )}
        <h2 className="font-display text-2xl uppercase">How it works</h2>
        <p className="mt-2 max-w-prose text-muted-foreground">{c.how}</p>
        <h2 className="mt-10 font-display text-2xl uppercase">Questions</h2>
        <dl className="mt-3 divide-y divide-border border-y border-border">
          {c.faq.map(f => <div key={f.q} className="py-4"><dt className="font-medium">{f.q}</dt><dd className="mt-1 text-muted-foreground">{f.a}</dd></div>)}
        </dl>
        <h2 className="mt-10 font-display text-2xl uppercase">Run it live</h2>
        <p className="mb-4 mt-2 text-muted-foreground">The same simulation, running in your browser.</p>
        <div className="max-w-[300px] overflow-hidden rounded-sm ring-1 ring-mint/30"><SimFrame spec={v.spec} /></div>
        {playable(v) && <Link href={`/play?spec=${v.spec}`} className="mt-4 inline-block border border-border px-4 py-3 font-mono text-xs uppercase tracking-widest hover:border-mint hover:text-mint">Change it yourself</Link>}
      </div>
      <section className="md:col-span-2">
        <div className="mb-4 flex items-baseline justify-between gap-4">
          <h2 className="font-display text-2xl uppercase">Watch next</h2>
          <Link href="/videos" className="font-mono text-xs uppercase tracking-widest text-mint">All videos →</Link>
        </div>
        <VideoList videos={related} />
      </section>
    </article>
  );
}
