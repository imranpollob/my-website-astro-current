import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";
import tailwind from "@astrojs/tailwind";

// https://astro.build/config
export default defineConfig({
  // The apex domain redirects to www, so canonical URLs and the sitemap use www.
  site: "https://www.imranpollob.com",
  // The site-search page was removed; send old links to the homepage.
  redirects: {
    "/search": "/",
    // The ongoing ZK project page became BindCheck once the paper was submitted.
    "/research/zk-security": "/research/bindcheck",
  },
  integrations: [
    // /music-lab/ is a private listening page: keep it out of the sitemap (it is also noindex).
    sitemap({ filter: page => !page.includes("/music-lab/") }),
    tailwind({ applyBaseStyles: false }),
  ],
});
