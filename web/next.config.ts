import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  env: { BUILD_TIME: String(Date.now()) },   // fixed once per build: pages may not call new Date() while prerendering
  cacheComponents: true,
  partialPrefetching: true,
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
