import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  env: { BUILD_TIME: String(Date.now()) },   // fixed once per build: pages may not call new Date() while prerendering
  cacheComponents: true,
  partialPrefetching: true,
  // picture pages were first published under names that gave the answer away
  redirects: async () => [['paint-heart', 'mystery-picture-52'], ['paint-cat', 'mystery-picture-53'], ['paint-flag', 'mystery-flag-54'], ['paint-smiley', 'mystery-picture-55'], ['paint-earth', 'mystery-picture-56'], ['flag-japan', 'mystery-flag-62']]
    .map(([from, to]) => ({ source: `/videos/${from}`, destination: `/videos/${to}`, permanent: true })),
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
