import { Cube, GithubLogoIcon, Globe } from "@phosphor-icons/react/dist/ssr";
import { campusHome, type Locale } from "../locale";
import { ThemeToggle } from "./theme-toggle";

export function CampusLinks({ locale, old, tour = false }: {
  locale: Locale;
  old: boolean;
  tour?: boolean;
}) {
  const zh = locale === "zh";
  const path = tour ? "tour/" : "";
  const campuses = [
    { old: false, label: zh ? "观山湖校区" : "Guanshanhu", short: zh ? "观山湖" : "New" },
    { old: true, label: zh ? "杏坛巷老校区" : "Old campus", short: zh ? "老校区" : "Old" },
  ];
  return campuses.map((item) => (
    <a
      key={item.label}
      href={campusHome(locale, item.old) + path}
      aria-current={old === item.old ? "page" : undefined}
      aria-label={tour && !zh && !item.old ? "Guanshanhu · New campus" : item.label}
    >
      <span>{item.label}</span>
      {tour && <b aria-hidden>{item.short}</b>}
    </a>
  ));
}

export function SiteHeader({ locale, page, old }: {
  locale: Locale;
  page: "home" | "tour" | "unsupported";
  old: boolean;
}) {
  const zh = locale === "zh";
  const home = campusHome(locale, old);
  const alternateHome = campusHome(zh ? "en" : "zh", old);
  const alternate = zh ? "en" : "zh-Hans";
  const githubLabel = zh ? "在 GitHub 上查看校友项目（新标签页）" : "View the alumni project on GitHub (opens in a new tab)";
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
        {page === "tour" ? (
          <CampusLinks locale={locale} old={old} tour />
        ) : (
          <a href={home + "tour/"}>
            <Cube size={18} aria-hidden />{zh ? "校园漫游" : "Campus tour"}
          </a>
        )}
      </nav>
      <div>
        <a
          href="https://github.com/gyyz-3d"
          target="_blank"
          rel="noopener noreferrer"
          aria-label={githubLabel}
          title={githubLabel}
        >
          <GithubLogoIcon size={22} weight="fill" aria-hidden />
        </a>
        <ThemeToggle zh={zh} />
        <a className="language" href={alternateHome + (page === "home" ? "" : page + "/")}
          lang={alternate} hrefLang={alternate} aria-label={zh ? "English" : "简体中文"}>
          <Globe size={18} aria-hidden />
          <span>{zh ? "English" : "简体中文"}</span>
          <b aria-hidden>{zh ? "EN" : "中"}</b>
        </a>
      </div>
    </header>
  );
}
