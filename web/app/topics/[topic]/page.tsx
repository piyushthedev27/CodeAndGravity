import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { JsonLd } from '@/components/json-ld';
import { VideoList } from '@/components/video-row';
import { SITE } from '@/lib/site';
import { getVideos, newest, TOPICS } from '@/lib/videos';

export const generateStaticParams = () => TOPICS.map(t => ({ topic: t.slug }));
const find = (slug: string) => TOPICS.find(t => t.slug === slug);

export async function generateMetadata(props: PageProps<'/topics/[topic]'>): Promise<Metadata> {
  const t = find((await props.params).topic); if (!t) return {};
  const url = `/topics/${t.slug}`;
  return { title: t.seo, description: t.intro, alternates: { canonical: url }, openGraph: { type: 'website', title: t.seo, description: t.intro, url } };
}

export default async function Topic(props: PageProps<'/topics/[topic]'>) {
  const t = find((await props.params).topic); if (!t) notFound();
  const videos = newest(getVideos()).filter(v => t.kinds.includes(v.kind));
  return (
    <div className="mx-auto w-full max-w-6xl px-5 pb-24 pt-8">
      <JsonLd data={{ '@context': 'https://schema.org', '@type': 'CollectionPage', name: t.seo, description: t.intro, url: `${SITE.url}/topics/${t.slug}`,
        hasPart: videos.map(v => ({ '@type': 'WebPage', name: v.seoTitle, url: `${SITE.url}/videos/${v.slug}` })) }} />
      <p className="font-mono text-xs uppercase tracking-[0.25em] text-muted-foreground">Topic</p>
      <h1 className="font-display text-6xl uppercase">{t.name}</h1>
      <p className="mt-4 max-w-xl text-lg text-muted-foreground">{t.intro}</p>
      <div className="mt-10"><VideoList videos={videos} /></div>
    </div>
  );
}
