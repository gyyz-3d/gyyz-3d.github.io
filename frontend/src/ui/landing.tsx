import { CampusDiscovery } from "./campus-discovery";
import { campusHome, type Locale } from "../locale";
import { guiyangCampus } from "../scenes/guiyang-campus";
import { oldCampus } from "../scenes/old-campus";
import { AstryxRoot } from "./astryx-root";
import { FooterContact } from "./footer-contact";
import { CampusHome } from "./campus-home";
import { SiteHeader } from "./site-header";

// SVGs from Simple Icons and the Astryx site favicon.
const technologies = [
  { name: "Next.js", href: "https://nextjs.org/", icon: "nextdotjs" },
  { name: "Bun", href: "https://bun.com/", icon: "bun" },
  { name: "Astryx", href: "https://astryx.atmeta.com/", icon: "astryx" },
  { name: "Three.js", href: "https://threejs.org/", icon: "threedotjs" },
];

export function Landing({
  locale,
  unsupported = false,
  old = false,
}: {
  locale: Locale;
  unsupported?: boolean;
  old?: boolean;
}) {
  const zh = locale === "zh";
  if (!unsupported) {
    return (
      <AstryxRoot locale={locale}>
        <CampusHome
          locale={locale}
          discovery={[
            <CampusDiscovery key="new" locale={locale} old={false} />,
            <CampusDiscovery key="old" locale={locale} old />,
          ]}
        >
          <footer className="home-footer">
            <FooterContact locale={locale} />
            <span className="site-notice">
              {zh
                ? "校友开发 · 非贵阳一中官网"
                : "Alumni-built · Not the school’s official website"}
            </span>
            <nav className="landing-stack" aria-labelledby="stack-label">
              <span id="stack-label">{zh ? "技术栈" : "Built with"}</span>
              {technologies.map(({ name, href, icon }) => (
                <a key={name} href={href} aria-label={name} title={name}>
                  <span
                    aria-hidden
                    style={{ maskImage: `url(/stack/${icon}.svg)` }}
                  />
                </a>
              ))}
            </nav>
          </footer>
        </CampusHome>
      </AstryxRoot>
    );
  }

  const campus = (old ? oldCampus : guiyangCampus)(locale, (path) => path);
  const tour = campusHome(locale, old) + "tour/";
  return (
    <AstryxRoot locale={locale}>
      <div className="landing" data-campus={campus.id}>
        <SiteHeader locale={locale} old={old} page="unsupported" />
        <main className="compatibility">
          <p>
            {old
              ? zh
                ? "杏坛巷老校区"
                : "Old campus · Xingtan Lane"
              : zh
                ? "观山湖校区"
                : "Guanshanhu Campus"}
          </p>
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
            <a href={tour}>{zh ? "重新检测" : "Check again"}</a>
            <a href={campusHome(locale, old) + "#explore-title"}>
              {zh ? "浏览校园图志" : "Read campus guides"}
            </a>
            <a href={campus.poster}>
              {zh ? "查看静态全景" : "View campus image"}
            </a>
          </nav>
        </main>
        <div className="campus-art" />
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
      </div>
    </AstryxRoot>
  );
}
