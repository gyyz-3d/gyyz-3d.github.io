import { guides } from "../src/content/guides";
import { origin, localized } from "../src/site-urls";
export const dynamic = "force-static";
export default function sitemap() {
  return (["zh", "en"] as const).flatMap((locale) =>
    [
      "/",
      "/old/",
      "/guides/",
      "/old/guides/",
      ...guides.map((g) => "/guides/" + g.slug + "/"),
    ].map((path) => ({ url: origin + localized(locale, path) })),
  );
}
