// Single place for site-wide facts. A production build without NEXT_PUBLIC_SITE_URL must not publish localhost addresses (it did on 2026-10-31).
export const SITE = {
  name: 'Code and Gravity',
  url: process.env.NEXT_PUBLIC_SITE_URL ?? (process.env.NODE_ENV === 'production' ? 'https://www.codeandgravity.me' : 'http://localhost:3000'),
  tagline: 'Satisfying ball physics, made with code.',
  youtube: 'https://www.youtube.com/channel/UCBdYaXe_y7O38bzZJSzQxTA',
  subscribe: 'https://www.youtube.com/channel/UCBdYaXe_y7O38bzZJSzQxTA?sub_confirmation=1',   // opens the channel with the Subscribe confirmation
  instagram: 'https://www.instagram.com/codeandgravity',
};
