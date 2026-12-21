import { CaretDown, ShieldCheck } from "@phosphor-icons/react/dist/ssr";
import type { Locale } from "../locale";
import { localized } from "../site-urls";
import { SiteHeader } from "./site-header";
import { AstryxRoot } from "./astryx-root";
import { PrivacyChoice } from "./site-analytics";

export function Privacy({ locale }: { locale: Locale }) {
  const zh = locale === "zh";
  return (
    <AstryxRoot locale={locale}>
      <div className="privacy-page">
        <SiteHeader
          locale={locale}
          old={false}
          page="guide"
          alternatePath={localized(zh ? "en" : "zh", "/privacy/")}
        />
        <main className="privacy-content">
          <ShieldCheck size={38} weight="duotone" aria-hidden />
          <h1>{zh ? "隐私设置" : "Privacy settings"}</h1>
          <p>
            {zh
              ? "无需开启统计，也能完整浏览两个校区。"
              : "Both campuses are open to explore with analytics off."}
          </p>
          <section aria-labelledby="analytics-label">
            <div>
              <h2 id="analytics-label">
                {zh ? "访问统计" : "Usage analytics"}
              </h2>
              <p>
                {zh
                  ? "默认开启。Umami Cloud 统计页面访问、分享和模型加载情况，你可以随时关闭。"
                  : "On by default. Umami Cloud measures page visits, sharing and model loading. You can turn it off anytime."}
              </p>
            </div>
            <PrivacyChoice locale={locale} />
          </section>
          <details>
            <summary>
              {zh ? "数据与本机存储" : "Data and local storage"}
              <CaretDown size={17} aria-hidden />
            </summary>
            <p>
              {zh
                ? "主题、地图标记和统计偏好保存在当前浏览器。清除网站数据会恢复默认设置。"
                : "Your browser saves your theme, map pin and analytics preferences. Clearing site data restores the defaults."}
            </p>
            <p>
              {zh
                ? "开启统计后，浏览器会连接 Umami Cloud。统计事件不含姓名、搜索词、网址参数或镜头片段。启用浏览器的「请勿跟踪」后，本站会停止统计。"
                : "When enabled, your browser connects to Umami Cloud. Events exclude names, search terms, query strings and camera fragments. This site respects Do Not Track."}
            </p>
            <p>
              {zh ? "网站由 GitHub Pages 托管。" : "Hosted on GitHub Pages."}
            </p>
          </details>
        </main>
      </div>
    </AstryxRoot>
  );
}
