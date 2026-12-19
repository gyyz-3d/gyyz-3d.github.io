import type { Locale } from "../locale";
import { guiyangCampus } from "../scenes/guiyang-campus";
import { AstryxRoot } from "./astryx-root";
import { compatibilityCheck } from "./compatibility";
import { GuiyangViewer } from "./guiyang-viewer";

export function Landing({
  locale,
  unsupported = false,
}: {
  locale: Locale;
  unsupported?: boolean;
}) {
  const zh = locale === "zh";
  const campus = guiyangCampus(locale, (path) => path);
  const alternate = zh ? "en" : "zh-Hans";
  return (
    <AstryxRoot locale={locale}>
      {!unsupported && (
        <script dangerouslySetInnerHTML={{ __html: compatibilityCheck }} />
      )}
      <main className="landing">
        <header>
          <strong>
            <svg
              width="34"
              height="36"
              viewBox="0 0 34 36"
              fill="none"
              aria-hidden="true"
            >
              <path d="M2 4v23q9 0 15 6 6-6 15-6V4L17 1Z" fill="currentColor" />
              <path
                stroke="#fff4cd"
                strokeWidth="1.5"
                d="M6 16q6 0 11 4 5-4 11-4m-22 5q6 0 11 4 5-4 11-4M17 20v6M12 12l5-5 5 5"
              />
            </svg>
            {zh ? "贵阳一中" : "Guiyang No. 1 High School"}
          </strong>
          <a
            href={(zh ? "/en/" : "/") + (unsupported ? "unsupported/" : "")}
            lang={alternate}
            hrefLang={alternate}
          >
            <svg
              width="18"
              height="18"
              viewBox="0 0 20 20"
              stroke="currentColor"
              fill="none"
              strokeWidth="1.4"
              aria-hidden="true"
            >
              <circle cx="10" cy="10" r="8" />
              <ellipse cx="10" cy="10" rx="3.6" ry="8" />
              <path d="M2 10h16" />
            </svg>
            {zh ? "English" : "简体中文"}
          </a>
        </header>
        {unsupported ? (
          <section className="compatibility">
            <p>{zh ? "观山湖校区" : "Guanshanhu Campus"}</p>
            <h1>
              {zh
                ? "当前浏览器无法开启 3D 导览"
                : "3D is unavailable in this browser"}
            </h1>
            <p>
              {zh
                ? "请使用最新版浏览器，开启图形加速后重试。若在微信等应用内浏览，请用系统浏览器打开此页。"
                : "Update your browser and enable graphics acceleration. If you opened this link in an app, try your device’s browser."}
            </p>
            <nav>
              <a href={zh ? "/" : "/en/"}>{zh ? "重新检测" : "Check again"}</a>
              <a href={campus.poster}>
                {zh ? "查看静态全景" : "View campus image"}
              </a>
            </nav>
          </section>
        ) : (
          <section>
            <p>{zh ? "观山湖校区" : "Guanshanhu Campus"}</p>
            <h1>{zh ? "校园漫游" : "Campus tour"}</h1>
            <p>
              {zh
                ? "从南明门出发，走到丫丫湖畔。"
                : "From Nanming Gate to the shores of Yaya Lake."}
            </p>
            <GuiyangViewer locale={locale} idPrefix="campus" campus={campus} />
            <noscript>
              {zh
                ? "请启用 JavaScript 以打开导览。"
                : "Enable JavaScript to open the tour."}
            </noscript>
          </section>
        )}
        <footer>
          <span>
            {zh
              ? `${campus.areas.length} 个分区 · ${campus.landmarks.length} 处地标`
              : `${campus.areas.length} areas · ${campus.landmarks.length} landmarks`}
          </span>
          <span>
            {zh
              ? "校园示意模型 · 非等比例"
              : "Illustrative model · Not to scale"}
          </span>
        </footer>
      </main>
    </AstryxRoot>
  );
}
