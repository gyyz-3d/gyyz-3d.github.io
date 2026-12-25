import type { Locale } from "./locale";
import { localized, origin } from "./site-urls";

// Date of the bilingual campus content revision, not the build timestamp.
const contentUpdated = "2026-12-21";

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
    other: {
      dateUpdate: path === "/guides/" || path === "/guides/cuishan/"
        ? "2026-12-24"
        : /^\/(old\/)?(guides\/)?$/.test(path)
        ? "2026-12-22"
        : contentUpdated,
    },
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
