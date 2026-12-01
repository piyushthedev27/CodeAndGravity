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
  title: { default: `Satisfying Ball Physics Videos & Games · ${SITE.name}`, template: `%s · ${SITE.name}` },
  description: 'Watch and play satisfying ball physics videos: guess the flag, colour battles, dominoes, pendulum waves, ball escapes, plinko and guess the song. New video every day.',
  openGraph: { siteName: SITE.name, type: 'website' },
  twitter: { card: 'summary_large_image' },
  robots: { index: true, follow: true, googleBot: { index: true, follow: true, 'max-image-preview': 'large', 'max-video-preview': -1, 'max-snippet': -1 } },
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
        <header className="mx-auto flex w-full max-w-6xl flex-wrap items-center justify-between gap-y-3 px-5 py-5">
          <Link href="/" className="flex items-center gap-2 text-mint">
            <RingMark />
            <span className="font-display text-lg uppercase tracking-wide text-foreground sm:text-xl">Code and Gravity</span>
          </Link>
          <nav className="flex gap-4 sm:gap-6 font-mono text-xs uppercase tracking-widest text-muted-foreground">
            <Link href="/guess-the-song" className="hover:text-pink">Quiz</Link>
            <Link href="/learn" className="hover:text-mint">Learn</Link>
            <Link href="/play" className="hover:text-mint">Play</Link>
            <Link href="/videos" className="hover:text-mint">Videos</Link>
            <a href={SITE.instagram} className="hidden hover:text-pink sm:inline">Instagram</a>
            <a href={SITE.subscribe} className="border border-mint px-2 text-mint hover:bg-mint hover:text-ink">Subscribe</a>
          </nav>
        </header>
        <main className="flex-1">{children}</main>
        <footer className="mx-auto w-full max-w-6xl border-t border-border px-5 py-8 font-mono text-xs text-muted-foreground">
          <p className="mb-3 text-sm text-foreground">A new ball-physics loop every day. <a href={SITE.subscribe} className="text-mint underline underline-offset-4">Subscribe on YouTube</a> · <a href={SITE.instagram} className="text-pink underline underline-offset-4">Follow on Instagram</a></p>
          © {SITE.name} · <Link href="/about" className="hover:text-mint">About</Link> · every video is made from a JSON file and a physics engine.
        </footer>
      </body>
    </html>
  );
}
