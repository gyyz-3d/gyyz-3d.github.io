"use client";

import { GameEntry } from "./game-entry";
import { ArrowRight } from "@phosphor-icons/react/dist/ssr";
import { usePathname } from "next/navigation";
import { type MouseEvent, type ReactNode, useEffect, useMemo } from "react";
import { campusHome, campusLabels, homeMetadata, type Locale } from "../locale";
import { StructuredData } from "./structured-data";
import { SiteHeader } from "./site-header";

function switchCampus(event: MouseEvent<HTMLAnchorElement>) {
  if (
    event.button !== 0 ||
    event.ctrlKey ||
    event.metaKey ||
    event.shiftKey ||
    event.altKey
  ) {
    return;
  }

  event.preventDefault();
  if (event.currentTarget.pathname !== window.location.pathname) {
    window.history.pushState(null, "", event.currentTarget.href);
  }
}

// Native history updates keep the artwork mounted and retain the initial head.
function syncHomeHead({
  title,
  description,
  alternates,
  openGraph,
  other,
}: ReturnType<typeof homeMetadata>) {
  document.title = title;
  if (other.dateUpdate) {
    document.querySelector('meta[name="dateUpdate"]')?.setAttribute(
      "content",
      other.dateUpdate,
    );
  }
  document
    .querySelector('link[rel="canonical"]')
    ?.setAttribute("href", alternates.canonical);
  for (
    const [name, value] of Object.entries({
      title,
      description,
      url: alternates.canonical,
      image: openGraph.images[0].url,
      "image:alt": title,
    })
  ) {
    document
      .querySelector('meta[property="og:' + name + '"]')
      ?.setAttribute("content", value);
    document
      .querySelector('meta[name="twitter:' + name + '"]')
      ?.setAttribute("content", value);
  }
  document
    .querySelector('meta[name="description"]')
    ?.setAttribute("content", description);
  for (const [lang, href] of Object.entries(alternates.languages)) {
    document
      .querySelector(`link[hreflang="${lang}"]`)
      ?.setAttribute("href", href);
  }
}

export function CampusHome({
  locale,
  children,
}: {
  locale: Locale;
  children: ReactNode;
}) {
  const zh = locale === "zh";
  const old = /\/old\/?$/.test(usePathname());

  const meta = useMemo(() => homeMetadata(locale, old), [locale, old]);

  useEffect(() => {
    syncHomeHead(meta);
  }, [meta]);

  return (
    <div className="landing" data-campus={old ? "xingtan" : "guiyang"}>
      <StructuredData
        locale={locale}
        type="WebPage"
        url={meta.alternates.canonical}
        name={meta.title}
        description={meta.description}
        parts={["guides/", "tour/"].map((path) =>
          meta.alternates.canonical + path
        )}
      />
      <SiteHeader locale={locale} old={old} page="home" />
      <main>
        <nav
          className="campus-choice"
          aria-label={zh ? "选择校区" : "Choose campus"}
        >
          {campusLabels(locale).map((item) => (
            <a
              key={item.label}
              href={campusHome(locale, item.old)}
              aria-current={item.old === old ? "page" : undefined}
              onClick={switchCampus}
            >
              {item.label}
            </a>
          ))}
        </nav>
        <h1>{zh ? "校园漫游" : "Campus tour"}</h1>
        <p className="campus-description" aria-live="polite" aria-atomic="true">
          <span aria-hidden={old}>
            {zh
              ? "从南明门出发，走到丫丫湖畔。"
              : "From Nanming Gate to the shores of Yaya Lake."}
          </span>
          <span aria-hidden={!old}>
            {zh
              ? "重走一中桥，回到南明河畔的杏坛巷 1 号。"
              : "Cross Yizhong Bridge to 1 Xingtan Lane."}
          </span>
        </p>
        <div className="campus-actions">
          <a
            className="viewer-trigger"
            href={campusHome(locale, old) + "tour/"}
          >
            {zh ? "进入 3D 导览" : "Explore in 3D"}{" "}
            <ArrowRight size={20} aria-hidden />
          </a>
          {!old && <GameEntry locale={locale} href={"/game/?lang=" + locale} />}
        </div>
      </main>
      <div className="campus-art">
        <p className="reconstruction-note" aria-hidden={!old}>
          {zh
            ? "约 2005 年 · 依据老照片推测复原"
            : "Circa 2005 · Approximation based on historic photos"}
        </p>
      </div>
      {children}
    </div>
  );
}
