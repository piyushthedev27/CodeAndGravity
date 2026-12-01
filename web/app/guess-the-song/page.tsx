import type { Metadata } from 'next';
import { JsonLd } from '@/components/json-ld';
import { QuizClient } from '@/components/quiz-client';
import { VideoList } from '@/components/video-row';
import { pretty } from '@/lib/content';
import { SITE } from '@/lib/site';
import { getVideos, newest } from '@/lib/videos';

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
  const videos = newest(getVideos()).filter(v => v.kind === 'song');
  const songs = videos.map(v => ({ spec: v.spec, name: pretty(String(v.params.banner)) }));
  return (
    <div className="mx-auto w-full max-w-6xl px-5 pb-24 pt-8">
      <JsonLd data={{ '@context': 'https://schema.org', '@graph': [
        { '@type': 'WebApplication', name: 'Guess the song: bouncing ball quiz', url: `${SITE.url}/guess-the-song`, applicationCategory: 'GameApplication', operatingSystem: 'Any (web browser)', offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' } },
        { '@type': 'FAQPage', mainEntity: FAQ.map(f => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })) },
      ] }} />
      <h1 className="font-display text-6xl uppercase">Guess the song</h1>
      <p className="mb-10 mt-3 max-w-xl text-lg text-muted-foreground">A ball bounces. Every bounce plays one note. Can you name the song?</p>
      <QuizClient songs={songs} />
      <h2 className="mt-20 font-display text-2xl uppercase">How it works</h2>
      <dl className="mt-3 max-w-2xl divide-y divide-border border-y border-border">
        {FAQ.map(f => <div key={f.q} className="py-4"><dt className="font-medium">{f.q}</dt><dd className="mt-1 text-muted-foreground">{f.a}</dd></div>)}
      </dl>
      <h2 className="mt-12 font-display text-2xl uppercase">Watch them as videos</h2>
      <div className="mt-4"><VideoList videos={videos} /></div>
    </div>
  );
}
