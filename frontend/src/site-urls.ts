import type { Locale } from "./locale";
export const origin = "https://gyyz-3d.github.io";
export const localized = (locale: Locale, path: string) =>
  (locale === "zh" ? "" : "/en") + path;
export const guidePath = (locale: Locale, slug: string) =>
  localized(locale, "/guides/" + slug + "/");
export function shareUrl(href: string) {
  const url = new URL(href);
  url.search = "";
  return url.href;
}
