import type { Locale } from "../locale";
import { origin } from "../site-urls";

// The root URL is also the Guanshanhu homepage. Keep the site identity
// independent of the active campus, language and selected camera.
const site = {
  "@type": "WebSite",
  "@id": origin + "/#website",
  url: origin + "/",
  name: "贵阳一中 · 双校区 3D 导览",
  inLanguage: ["zh-Hans", "en"],
};

export function StructuredData({
  locale,
  type,
  url,
  name,
  description,
  parts,
}: {
  locale: Locale;
  type: "WebPage" | "CollectionPage" | "WebApplication";
  url: string;
  name: string;
  description: string;
  parts?: string[];
}) {
  const data = {
    "@context": "https://schema.org",
    "@type": type,
    "@id": url,
    url,
    name,
    description,
    inLanguage: locale === "zh" ? "zh-Hans" : "en",
    isPartOf: site,
    hasPart: parts?.map((part) => ({ "@id": part })),
  };
  return (
    <script
      type="application/ld+json"
      dangerouslySetInnerHTML={{
        __html: JSON.stringify(data).replace(/</g, "\\u003c"),
      }}
    />
  );
}
