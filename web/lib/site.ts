// Single place for site-wide facts. Domain is not bought yet: set NEXT_PUBLIC_SITE_URL in .env.local when it is.
export const SITE = {
  name: 'Code and Gravity',
  url: process.env.NEXT_PUBLIC_SITE_URL ?? 'http://localhost:3000',
  tagline: 'Satisfying ball physics, made with code.',
  youtube: 'https://www.youtube.com/channel/UCBdYaXe_y7O38bzZJSzQxTA',
  instagram: 'https://www.instagram.com/codeandgravity',
};
