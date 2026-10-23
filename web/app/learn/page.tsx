import type { Metadata } from 'next';
import Link from 'next/link';
import { ARTICLES } from '@/lib/learn';

export const metadata: Metadata = {
  title: 'Learn the physics behind the loops',
  description: 'Short explainers on plinko and the bell curve, bouncing-ball music, spinning-ring escapes, exponential growth and deterministic simulation.',
  alternates: { canonical: '/learn' },
};

export default function Learn() {
  return (
    <div className="mx-auto w-full max-w-6xl px-5 pb-24 pt-8">
      <h1 className="font-display text-6xl uppercase">Learn</h1>
      <p className="mb-10 mt-3 max-w-xl text-lg text-muted-foreground">The maths and code behind every video, explained in plain words.</p>
      <ul className="divide-y divide-border border-y border-border">
        {ARTICLES.map(a => (
          <li key={a.slug}>
            <Link href={`/learn/${a.slug}`} className="group block py-5">
              <span className="block font-display text-2xl uppercase group-hover:text-mint">{a.title}</span>
              <span className="mt-1 block max-w-2xl text-muted-foreground">{a.description}</span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
