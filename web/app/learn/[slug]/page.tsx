import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { JsonLd } from '@/components/json-ld';
import { SimFrame } from '@/components/sim-frame';
import { ARTICLES, getArticle } from '@/lib/learn';
import { SITE } from '@/lib/site';

export const generateStaticParams = () => ARTICLES.map(a => ({ slug: a.slug }));

export async function generateMetadata(props: PageProps<'/learn/[slug]'>): Promise<Metadata> {
  const a = getArticle((await props.params).slug); if (!a) return {};
  return { title: a.title, description: a.description, alternates: { canonical: `/learn/${a.slug}` }, openGraph: { type: 'article', publishedTime: a.date } };
}

export default async function Article(props: PageProps<'/learn/[slug]'>) {
  const a = getArticle((await props.params).slug); if (!a) notFound();
  const url = `${SITE.url}/learn/${a.slug}`, more = ARTICLES.filter(o => o.slug !== a.slug).slice(0, 3);
  return (
    <article className="mx-auto grid w-full max-w-6xl gap-12 px-5 pb-24 pt-8 md:grid-cols-[1fr_320px]">
      <JsonLd data={{ '@context': 'https://schema.org', '@graph': [
        { '@type': 'Article', headline: a.title, description: a.description, datePublished: a.date, dateModified: a.date, mainEntityOfPage: url,
          author: { '@type': 'Organization', name: SITE.name, url: SITE.url }, publisher: { '@type': 'Organization', name: SITE.name, url: SITE.url } },
        { '@type': 'FAQPage', mainEntity: a.faq.map(f => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) },
        { '@type': 'BreadcrumbList', itemListElement: [['Home', SITE.url], ['Learn', `${SITE.url}/learn`], [a.title, url]].map(([name, item], i) => ({ '@type': 'ListItem', position: i + 1, name, item })) },
      ] }} />
      <div>
        <nav className="font-mono text-xs uppercase tracking-widest text-muted-foreground"><Link href="/learn" className="hover:text-mint">Learn</Link></nav>
        <h1 className="mt-4 font-display text-5xl uppercase leading-[0.95] sm:text-6xl">{a.title}</h1>
        <p className="mt-5 border-l-2 border-mint pl-4 text-xl leading-snug">{a.answer}</p>
        {a.sections.map(s => (
          <section key={s.h}>
            <h2 className="mt-10 font-display text-2xl uppercase">{s.h}</h2>
            {s.p.map(t => <p key={t} className="mt-3 max-w-prose text-muted-foreground">{t}</p>)}
          </section>
        ))}
        <h2 className="mt-12 font-display text-2xl uppercase">Questions</h2>
        <dl className="mt-3 divide-y divide-border border-y border-border">
          {a.faq.map(f => <div key={f.q} className="py-4"><dt className="font-medium">{f.q}</dt><dd className="mt-1 text-muted-foreground">{f.a}</dd></div>)}
        </dl>
        <p className="mt-8 font-mono text-xs uppercase tracking-widest text-muted-foreground">
          Try it: <Link href={`/play?spec=${a.sim}`} className="text-mint">open in the sandbox →</Link>
        </p>
        {a.sources.length > 0 && (
          <p className="mt-4 text-sm text-muted-foreground">Sources: {a.sources.map((s, i) => <span key={s.url}>{i > 0 && ' · '}<a href={s.url} rel="noopener" className="underline hover:text-mint">{s.label}</a></span>)}</p>
        )}
        <p className="mt-2 text-sm text-muted-foreground">By {SITE.name} · {a.date}</p>
      </div>
      <aside className="md:sticky md:top-6 md:self-start">
        {a.sim && <div className="overflow-hidden rounded-sm ring-1 ring-mint/30"><SimFrame spec={a.sim} /></div>}
        <div className="mt-6 font-mono text-xs uppercase tracking-widest">
          <p className="mb-2 text-muted-foreground">Watch the videos</p>
          <ul className="space-y-1">{a.videos.map(s => <li key={s}><Link href={`/videos/${s}`} className="text-mint hover:underline">{s.replace(/-/g, ' ')}</Link></li>)}</ul>
        </div>
      </aside>
      <section className="md:col-span-2">
        <h2 className="mb-4 font-display text-2xl uppercase">More to learn</h2>
        <ul className="divide-y divide-border border-y border-border">{more.map(o => <li key={o.slug}><Link href={`/learn/${o.slug}`} className="block py-3 hover:text-mint">{o.title}</Link></li>)}</ul>
      </section>
    </article>
  );
}
