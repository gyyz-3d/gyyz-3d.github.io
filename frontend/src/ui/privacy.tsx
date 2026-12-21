import { type Locale } from "../locale";
import { localized } from "../site-urls";
import { SiteHeader } from "./site-header";
import { AstryxRoot } from "./astryx-root";
import { PrivacyChoice } from "./site-analytics";
export function Privacy({ locale }: { locale: Locale }) {
  const zh = locale === "zh";
  return (
    <AstryxRoot locale={locale}>
      <div className="discovery">
        <SiteHeader
          locale={locale}
          old={false}
          page="guide"
          alternatePath={localized(zh ? "en" : "zh", "/privacy/")}
        />
        <main className="reading essay">
          <h1>{zh ? "隐私说明" : "Privacy"}</h1>
          <p>
            {zh
              ? "网站由 GitHub Pages 托管。浏览器会在本机保存主题、地标显示和统计偏好。即使不允许统计，也可以使用全部导览功能。"
              : "GitHub Pages hosts this site. Theme, map pin and analytics preferences are stored in your browser. The full tour works without analytics."}
          </p>
          <p>
            {zh
              ? "可选的 Umami Cloud 统计默认关闭。允许后，浏览器会向服务商发出请求，记录页面路径、浏览器设备信息、分享回流、分享操作和模型加载结果，用于改善导览。我们不发送姓名、搜索词、链接参数或镜头片段。可随时关闭，也可开启浏览器的「请勿跟踪」。"
              : "Optional Umami Cloud analytics is off by default. With permission, your browser contacts the provider to measure page paths, browser and device information, shared visits, sharing actions and loading outcomes. Names, searches, URL parameters and fragments are excluded. Disable it here or use Do Not Track."}
          </p>
          <PrivacyChoice locale={locale} />
        </main>
      </div>
    </AstryxRoot>
  );
}
