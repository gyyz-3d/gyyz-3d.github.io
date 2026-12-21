import type { Locale } from "./locale";
import { origin, localized } from "./site-urls";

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
