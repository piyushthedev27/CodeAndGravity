import type { Metadata } from 'next';
import Link from 'next/link';
import { SITE } from '@/lib/site';

export const metadata: Metadata = {
  title: 'About Code and Gravity',
  description: 'Code and Gravity makes satisfying ball physics videos from code. Every video is a small JSON file, a physics engine and a synthesised soundtrack.',
  alternates: { canonical: '/about' },
};

export default function About() {
  return (
    <div className="mx-auto w-full max-w-3xl px-5 pb-24 pt-8">
      <h1 className="font-display text-6xl uppercase">About</h1>
      <p className="mt-5 text-xl leading-snug">Code and Gravity makes satisfying ball physics videos with code: guess the flag, colour battles, dominoes, pendulum waves, ball escapes, plinko and guess-the-song games.</p>
      <h2 className="mt-10 font-display text-2xl uppercase">How a video is made</h2>
      <p className="mt-3 text-muted-foreground">Each video starts as a short JSON file that says which simulation to run, the colours, the melody and the seed. A physics engine written in JavaScript runs the simulation 60 times a second. The music and sound effects are synthesised in the browser, and the finished video is rendered frame by frame into an mp4.</p>
      <p className="mt-3 text-muted-foreground">Because the same file always gives the same result, everything you watch on YouTube and Instagram can also be played here, with the same ball path.</p>
      <h2 className="mt-10 font-display text-2xl uppercase">Explore</h2>
      <ul className="mt-3 space-y-1 text-mint">
        <li><Link href="/videos" className="hover:underline">All videos</Link></li>
        <li><Link href="/play" className="hover:underline">Play the simulations</Link></li>
        <li><Link href="/guess-the-song" className="hover:underline">Guess the song quiz</Link></li>
        <li><Link href="/learn" className="hover:underline">Learn the physics</Link></li>
      </ul>
      <h2 className="mt-10 font-display text-2xl uppercase">Follow</h2>
      <p className="mt-3 text-muted-foreground">New videos are posted on <a href={SITE.youtube} className="text-mint hover:underline">YouTube</a> and <a href={SITE.instagram} className="text-mint hover:underline">Instagram</a>. Send questions or ideas as a message on either account.</p>
    </div>
  );
}
