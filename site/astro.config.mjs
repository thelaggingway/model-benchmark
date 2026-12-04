import { defineConfig } from "astro/config";

// Static output: `pnpm build` writes plain HTML to dist/, ready for Cloudflare Pages.
export default defineConfig({
  output: "static",
  trailingSlash: "always",
});
