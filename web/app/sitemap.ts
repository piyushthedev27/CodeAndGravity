import type { MetadataRoute } from 'next';
import { copyFor } from '@/lib/content';
import { ARTICLES } from '@/lib/learn';
import { SITE } from '@/lib/site';
import { getVideos, newest, TOPICS } from '@/lib/videos';

// Next writes video fields into the XML as they are, so escape them here.
const xml = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export default function sitemap(): MetadataRoute.Sitemap {
  const videos = newest(getVideos()), changed = videos[0]?.published;       // list pages change when a video is added
  const lists = ['', '/videos', '/guess-the-song', '/play', ...TOPICS.filter(t => videos.some(v => t.kinds.includes(v.kind))).map(t => `/topics/${t.slug}`)];
  return [
    ...lists.map(p => ({ url: `${SITE.url}${p}`, lastModified: changed })),
    ...['/learn', '/about', ...ARTICLES.map(a => `/learn/${a.slug}`)].map(p => ({ url: `${SITE.url}${p}` })),
    ...videos.map(v => ({ url: `${SITE.url}/videos/${v.slug}`, lastModified: v.published,
      videos: v.thumb && v.ytId ? [{ title: xml(v.seoTitle), description: xml(copyFor(v).answer), thumbnail_loc: v.thumb, player_loc: `https://www.youtube.com/embed/${v.ytId}`,
        duration: Math.round(v.duration), publication_date: v.published }] : undefined })),
  ];
}
