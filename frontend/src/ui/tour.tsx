import { campusHome, type Locale } from "../locale";
import { origin } from "../site-urls";
import { guiyangCampus } from "../scenes/guiyang-campus";
import { oldCampus } from "../scenes/old-campus";
import { AstryxRoot } from "./astryx-root";
import { GuiyangViewer } from "./guiyang-viewer";
import { SiteHeader } from "./site-header";
import { compatibilityCheck } from "./compatibility";

export function Tour({
  locale,
  old = false,
}: {
  locale: Locale;
  old?: boolean;
}) {
  const zh = locale === "zh";
  const scene = old ? oldCampus : guiyangCampus;
  const campus = scene(locale, (path) => path);
  const unsupported = campusHome(locale, old) + "unsupported/";
  // Only translated labels are needed for cross-language searches. Keep both
  // scene generators and the other campus's data out of the client bundle.
  const alternate = scene(zh ? "en" : "zh", (path) => path).landmarks.map(
    ({ id, label, pinLabel }) => ({ id, label, pinLabel }),
  );
  return (
    <AstryxRoot locale={locale}>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "WebApplication",
            name: campus.caption,
            url: origin + campusHome(locale, old) + "tour/",
            inLanguage: zh ? "zh-Hans" : "en",
            description: campus.overview.description,
          }).replace(/</g, "\\u003c"),
        }}
      />
      <script
        data-model={campus.model}
        data-unsupported={unsupported}
        dangerouslySetInnerHTML={{ __html: compatibilityCheck }}
      />
      <div className="tour-page">
        <SiteHeader locale={locale} page="tour" old={old} />
        <main className="tour">
          <h1 className="sr-only">{campus.caption}</h1>
          <noscript>
            <a href={campus.poster}>
              {zh ? "查看静态全景" : "View campus image"}
            </a>
          </noscript>
          <GuiyangViewer
            locale={locale}
            campus={campus}
            alternate={alternate}
            unsupported={unsupported}
          />
        </main>
      </div>
    </AstryxRoot>
  );
}
