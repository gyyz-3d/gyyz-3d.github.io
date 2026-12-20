import type { Locale } from "../locale";
import { guiyangCampus } from "../scenes/guiyang-campus";
import { AstryxRoot } from "./astryx-root";
import { GuiyangViewer } from "./guiyang-viewer";
import { SiteHeader } from "./site-header";
import { compatibilityCheck } from "./compatibility";

export function Tour({ locale }: { locale: Locale }) {
  const zh = locale === "zh";
  const campus = guiyangCampus(locale, (path) => path);
  return (
    <AstryxRoot locale={locale}>
      <script data-model={campus.model} dangerouslySetInnerHTML={{ __html: compatibilityCheck }} />
      <div className="tour-page">
        <SiteHeader locale={locale} page="tour" />
        <main className="tour">
          <h1 className="sr-only">{zh ? "校园漫游" : "Campus tour"}</h1>
          <noscript>
            <a href={campus.poster}>{zh ? "查看静态全景" : "View campus image"}</a>
          </noscript>
          <GuiyangViewer locale={locale} idPrefix="campus" campus={campus} />
        </main>
      </div>
    </AstryxRoot>
  );
}
