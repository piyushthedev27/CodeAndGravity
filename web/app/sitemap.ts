import type { MetadataRoute } from 'next';
import { ARTICLES } from '@/lib/learn';
import { SITE } from '@/lib/site';
import { getVideos, TOPICS } from '@/lib/videos';

export default function sitemap(): MetadataRoute.Sitemap {
  const paths = ['', '/play', '/guess-the-song', '/learn', '/about', ...ARTICLES.map(a => `/learn/${a.slug}`), '/videos', ...TOPICS.map(t => `/topics/${t.slug}`), ...getVideos().map(v => `/videos/${v.slug}`)];
  return paths.map(p => ({ url: `${SITE.url}${p}` }));
}
