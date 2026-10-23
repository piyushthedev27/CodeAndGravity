import type { Metadata } from 'next';
import Link from 'next/link';
import { JsonLd } from '@/components/json-ld';
import { QuizClient } from '@/components/quiz-client';
import { SITE } from '@/lib/site';
import { getVideos } from '@/lib/videos';

export const metadata: Metadata = {
  title: 'Guess the song: bouncing ball music quiz',
  description: 'Free guess-the-song game. A ball bounces and every bounce plays one note of a famous melody. Name the song, build your score and share it.',
  alternates: { canonical: '/guess-the-song' },
};

const FAQ = [
  { q: 'How does the bouncing ball guess the song game work?', a: 'A ball bounces inside a shape. Each bounce plays the next note of a famous melody. You pick the song name from four choices, and you see the answer after each round.' },
  { q: 'Why is it harder than hearing the song normally?', a: "The ball hits walls at its own pace, so the rhythm is not the song's real rhythm. You can only recognise the order of the notes." },
  { q: 'Do I need sound?', a: 'Yes. Tap the screen if you hear nothing, because some browsers wait for a tap before they play audio.' },
];

export default function GuessTheSong() {
  const songs = getVideos().filter(v => v.kind === 'song').map(v => ({ spec: v.spec, name: String(v.params.banner).toLowerCase().replace(/\b\w/g, c => c.toUpperCase()).replace(/ (In|Of|The)\b/g, m => m.toLowerCase()), slug: v.slug }));
  return (
    <div className="mx-auto w-full max-w-6xl px-5 pb-24 pt-8">
      <JsonLd data={{ '@context': 'https://schema.org', '@graph': [
        { '@type': 'WebApplication', name: 'Guess the song: bouncing ball quiz', url: `${SITE.url}/guess-the-song`, applicationCategory: 'GameApplication', operatingSystem: 'Any (web browser)', offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' } },
        { '@type': 'FAQPage', mainEntity: FAQ.map(f => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) },
      ] }} />
      <h1 className="font-display text-6xl uppercase">Guess the song</h1>
      <p className="mb-10 mt-3 max-w-xl text-lg text-muted-foreground">A ball bounces. Every bounce plays one note. Can you name the song?</p>
      <QuizClient songs={songs.map(({ spec, name }) => ({ spec, name }))} />
      <h2 className="mt-20 font-display text-2xl uppercase">How it works</h2>
      <dl className="mt-3 max-w-2xl divide-y divide-border border-y border-border">
        {FAQ.map(f => <div key={f.q} className="py-4"><dt className="font-medium">{f.q}</dt><dd className="mt-1 text-muted-foreground">{f.a}</dd></div>)}
      </dl>
      <h2 className="mt-12 font-display text-2xl uppercase">Watch them as videos</h2>
      <ul className="mt-3 flex flex-wrap gap-3 font-mono text-xs uppercase tracking-widest">
        {getVideos().filter(v => v.kind === 'song').map(v => <li key={v.slug}><Link href={`/videos/${v.slug}`} className="border border-border px-3 py-2 hover:border-pink hover:text-pink">{v.title}</Link></li>)}
      </ul>
    </div>
  );
}
