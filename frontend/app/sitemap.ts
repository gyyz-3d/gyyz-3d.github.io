import { guides } from "../src/content/guides";
import { lastModified } from "../src/site-metadata";
import { localized, origin } from "../src/site-urls";
export const dynamic = "force-static";
export default function sitemap() {
  return (["zh", "en"] as const).flatMap((locale) =>
    [
      "/",
      "/old/",
      "/guides/",
      "/old/guides/",
      ...guides.map((g) => "/guides/" + g.slug + "/"),
    ].map((path) => ({
      url: origin + localized(locale, path),
      lastModified: lastModified(path),
    }))
  );
}
