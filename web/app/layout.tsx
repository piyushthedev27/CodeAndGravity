import type { Metadata } from 'next';
import { Anton, JetBrains_Mono, Hanken_Grotesk } from 'next/font/google';
import Link from 'next/link';
import { RingMark } from '@/components/ring-mark';
import { SITE } from '@/lib/site';
import './globals.css';

const display = Anton({ weight: '400', subsets: ['latin'], variable: '--font-display-face' });
const mono = JetBrains_Mono({ subsets: ['latin'], variable: '--font-mono-face' });
const body = Hanken_Grotesk({ subsets: ['latin'], variable: '--font-body' });

export const metadata: Metadata = {
  metadataBase: new URL(SITE.url),
  title: { default: `${SITE.name} — ${SITE.tagline}`, template: `%s · ${SITE.name}` },
  description: 'Satisfying ball physics simulations you can watch and play: ball escape challenges, plinko and Galton board bell curves, and guess-the-song bouncing-ball music games.',
  openGraph: { siteName: SITE.name, type: 'website' },
  alternates: { canonical: '/' },
  verification: { google: process.env.NEXT_PUBLIC_GSC_TOKEN },   // Search Console: paste the HTML-tag token into web/.env.local
};

const jsonLd = {
  '@context': 'https://schema.org',
  '@graph': [
    { '@type': 'WebSite', '@id': `${SITE.url}/#site`, name: SITE.name, url: SITE.url },
    { '@type': 'Organization', '@id': `${SITE.url}/#org`, name: SITE.name, url: SITE.url, sameAs: [SITE.youtube, SITE.instagram] },
  ],
};

export default function RootLayout({ children }: LayoutProps<'/'>) {
  return (
    <html lang="en" className={`${display.variable} ${mono.variable} ${body.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col">
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
        <header className="mx-auto flex w-full max-w-6xl items-center justify-between px-5 py-5">
          <Link href="/" className="flex items-center gap-2 text-mint">
            <RingMark />
            <span className="font-display text-lg uppercase tracking-wide text-foreground sm:text-xl">Code and Gravity</span>
          </Link>
          <nav className="flex gap-4 sm:gap-6 font-mono text-xs uppercase tracking-widest text-muted-foreground">
            <Link href="/guess-the-song" className="hover:text-pink">Quiz</Link>
            <Link href="/learn" className="hover:text-mint">Learn</Link>
            <Link href="/play" className="hover:text-mint">Play</Link>
            <Link href="/videos" className="hover:text-mint">Videos</Link>
            <a href={SITE.youtube} className="hover:text-mint">YouTube</a>
            <a href={SITE.instagram} className="hover:text-pink">Instagram</a>
          </nav>
        </header>
        <main className="flex-1">{children}</main>
        <footer className="mx-auto w-full max-w-6xl border-t border-border px-5 py-8 font-mono text-xs text-muted-foreground">
          © {SITE.name} · <Link href="/about" className="hover:text-mint">About</Link> · every video is made from a JSON file and a physics engine.
        </footer>
      </body>
    </html>
  );
}
