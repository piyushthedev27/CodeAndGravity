import type { Metadata } from 'next';
import { JsonLd } from '@/components/json-ld';
import { PlayClient } from '@/components/play-client';
import { SITE } from '@/lib/site';
import { getVideos, playable } from '@/lib/videos';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export const metadata: Metadata = {
  title: 'Play ball physics simulations online',
  description: 'Play the ball escape, plinko and bouncing-ball simulations in your browser. Change the rings, gravity, ball speed and seed, then share your run with a link.',
  alternates: { canonical: '/play' },
};

export default function Play() {
  const videos = getVideos().filter(playable).map(v => ({ spec: v.spec, title: v.title, kind: v.kind, params: v.params,
    seed: JSON.parse(readFileSync(join(process.cwd(), '..', 'specs', `${v.spec}.json`), 'utf-8')).seed ?? 1 }));
  return (
    <div className="mx-auto w-full max-w-6xl px-5 pb-24 pt-8">
      <JsonLd data={{ '@context': 'https://schema.org', '@type': 'WebApplication', name: 'Ball physics sandbox', url: `${SITE.url}/play`, applicationCategory: 'GameApplication',
        operatingSystem: 'Any (web browser)', offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' } }} />
      <h1 className="font-display text-6xl uppercase">Play</h1>
      <p className="mb-10 mt-3 max-w-xl text-lg text-muted-foreground">Pick a simulation and change how it behaves. Tap the screen for sound. Copy the link to share the exact run you made.</p>
      <PlayClient videos={videos} />
    </div>
  );
}
