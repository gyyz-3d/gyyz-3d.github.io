import { origin } from "../src/site-urls";
export const dynamic = "force-static";
export default function robots() {
  return {
    rules: [
      {
        userAgent: [
          "ClaudeBot",
          "Claude-Web",
          "Claude-User",
          "Claude-SearchBot",
          "anthropic-ai",
        ],
        disallow: "/",
      },
      { userAgent: "*", allow: "/" },
    ],
    sitemap: origin + "/sitemap.xml",
  };
}
