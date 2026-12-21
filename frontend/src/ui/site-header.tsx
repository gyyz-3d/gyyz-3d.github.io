import { Cube, GithubLogoIcon, Globe } from "@phosphor-icons/react/dist/ssr";
import type { Locale } from "../locale";
import { ThemeToggle } from "./theme-toggle";

export function SiteHeader({ locale, page }: {
  locale: Locale;
  page: "home" | "tour" | "unsupported";
}) {
  const zh = locale === "zh";
  const home = zh ? "/" : "/en/";
  const alternate = zh ? "en" : "zh-Hans";
  const repositoryLabel = zh ? "在 GitHub 上查看项目（新标签页）" : "View project on GitHub (opens in a new tab)";
  return (
    <header className="site-header">
      <a className="wordmark" href={home} aria-label={zh ? "贵阳一中" : "Guiyang No. 1 High School"}>
        <svg width="32" height="34" viewBox="0 0 34 36" fill="none" aria-hidden>
          <path d="M2 4v23q9 0 15 6 6-6 15-6V4L17 1Z" fill="currentColor" />
          <path stroke="light-dark(#fff4cd,#163f39)" strokeWidth="1.5"
            d="M6 16q6 0 11 4 5-4 11-4m-22 5q6 0 11 4 5-4 11-4M17 20v6M12 12l5-5 5 5" />
        </svg>
        <span>{zh ? "贵阳一中" : "Guiyang No. 1 High School"}</span>
      </a>
      <nav aria-label={zh ? "主导航" : "Main"}>
        <a href={home} aria-current={page === "home" ? "page" : undefined}>
          {zh ? "首页" : "Home"}
        </a>
        <a href={home + "tour/"} aria-current={page === "tour" ? "page" : undefined}>
          <Cube size={18} aria-hidden />{zh ? "校园漫游" : "Campus tour"}
        </a>
      </nav>
      <div>
        <a
          href="https://github.com/gyyz-3d/gyyz-3d.github.io"
          target="_blank"
          rel="noopener noreferrer"
          aria-label={repositoryLabel}
          title={repositoryLabel}
        >
          <GithubLogoIcon size={22} weight="fill" aria-hidden />
        </a>
        <ThemeToggle zh={zh} />
        <a className="language" href={(zh ? "/en/" : "/") + (page === "home" ? "" : page + "/")}
          lang={alternate} hrefLang={alternate} aria-label={zh ? "English" : "简体中文"}>
          <Globe size={18} aria-hidden />
          <span>{zh ? "English" : "简体中文"}</span>
          <b aria-hidden>{zh ? "EN" : "中"}</b>
        </a>
      </div>
    </header>
  );
}
