import type { Locale } from "./locale";
import { localized, origin } from "./site-urls";

// Last substantive revision of each bilingual page, independent of build time.
// Leave unknown dates out of both the HTML and the sitemap.
const revisions: Readonly<Record<string, string | undefined>> = {
  "/": "2026-12-22",
  "/old/": "2026-12-22",
  "/guides/": "2026-12-25",
  "/old/guides/": "2026-12-25",
  "/guides/cuishan/": "2026-12-25",
  "/guides/nanming-lake/": "2026-12-25",
  "/guides/campus-landmarks/": "2026-12-22",
  "/guides/xingtan-memory/": "2026-12-24",
  "/guides/spring-fruit/": "2026-12-25",
  "/tour/": "2026-12-24",
  "/old/tour/": "2026-12-24",
};

export function lastModified(path: string) {
  return revisions[path];
}

export function pageMetadata(
  locale: Locale,
  path: string,
  title: string,
  description: string,
  cover: string,
) {
  const canonical = origin + localized(locale, path);
  const image = origin + "/guide-images/" + locale + "-" + cover + ".jpg";
  return {
    title,
    description,
    other: { dateUpdate: lastModified(path) },
    alternates: {
      canonical,
      languages: { "zh-Hans": origin + path, en: origin + "/en" + path },
    },
    openGraph: {
      type: "website" as const,
      url: canonical,
      title,
      description,
      images: [{ url: image, width: 1200, height: 630, alt: title }],
    },
    twitter: {
      card: "summary_large_image" as const,
      title,
      description,
      images: [image],
    },
  };
}
