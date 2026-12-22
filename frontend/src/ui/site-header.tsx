"use client";

import { useEffect, useRef } from "react";
import {
  BookOpen,
  CaretDown,
  Check,
  Cube,
  GithubLogoIcon,
  Globe,
} from "@phosphor-icons/react/dist/ssr";
import { campusHome, campusLabels, type Locale } from "../locale";
import { ThemeToggle } from "./theme-toggle";

function TourMenu({
  locale,
  old,
  active,
}: {
  locale: Locale;
  old: boolean;
  active: boolean;
}) {
  const menu = useRef<HTMLDetailsElement>(null);
  const hoverTimer = useRef<number | undefined>(undefined);
  const hovering = useRef(false);

  useEffect(() => {
    const details = menu.current!;
    function dismiss(event: PointerEvent) {
      if (!details.contains(event.target as Node)) details.open = false;
    }
    function escape(event: KeyboardEvent) {
      if (event.key !== "Escape") return;
      clearTimeout(hoverTimer.current);
      if (!details.open) return;
      if (details.contains(document.activeElement)) {
        details.querySelector("summary")?.focus();
      }
      details.open = false;
    }
    document.addEventListener("pointerdown", dismiss);
    document.addEventListener("keydown", escape);
    return () => {
      clearTimeout(hoverTimer.current);
      document.removeEventListener("pointerdown", dismiss);
      document.removeEventListener("keydown", escape);
    };
  }, []);

  return (
    <details
      className="tour-menu"
      ref={menu}
      data-active={active || undefined}
      onPointerEnter={(event) => {
        const details = event.currentTarget;
        if (event.pointerType !== "mouse" || details.open) return;
        hoverTimer.current = window.setTimeout(() => {
          hovering.current = true;
          details.open = true;
        }, 140);
      }}
      onPointerLeave={(event) => {
        clearTimeout(hoverTimer.current);
        if (hovering.current) event.currentTarget.open = false;
        hovering.current = false;
      }}
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) {
          event.currentTarget.open = false;
        }
      }}
    >
      <summary
        onClick={(event) => {
          clearTimeout(hoverTimer.current);
          // Clicking an already visible hover preview keeps it open for selection.
          if (hovering.current && menu.current?.open && event.detail) {
            event.preventDefault();
          }
          hovering.current = false;
        }}
        onKeyDown={(event) => {
          if (event.key !== "ArrowDown" || !menu.current) return;
          event.preventDefault();
          clearTimeout(hoverTimer.current);
          hovering.current = false;
          menu.current.open = true;
          menu.current.querySelector("a")?.focus();
        }}
      >
        <Cube size={18} aria-hidden />
        {locale === "zh" ? "校园漫游" : "Campus tour"}
        <CaretDown size={14} weight="bold" aria-hidden />
      </summary>
      <div
        className="tour-links"
        onFocus={() => {
          hovering.current = false;
        }}
      >
        {campusLabels(locale).map((item) => (
          <a
            key={item.label}
            href={campusHome(locale, item.old) + "tour/"}
            aria-current={old === item.old
              ? (active ? "page" : "true")
              : undefined}
          >
            {item.label}
            {old === item.old && <Check size={16} weight="bold" aria-hidden />}
          </a>
        ))}
        <a
          className="tour-directory"
          href={campusHome(locale, old) + "guides/"}
        >
          {locale === "zh" ? "校园图志" : "Campus guides"}
          <BookOpen size={17} aria-hidden />
        </a>
      </div>
    </details>
  );
}

export function SiteHeader({
  locale,
  page,
  alternatePath,
  old,
}: {
  locale: Locale;
  alternatePath?: string;
  page: "guide" | "home" | "tour" | "unsupported";
  old: boolean;
}) {
  const zh = locale === "zh";
  const home = campusHome(locale, old);
  const alternateHome = campusHome(zh ? "en" : "zh", old);
  const alternate = zh ? "en" : "zh-Hans";
  const githubLabel = zh
    ? "在 GitHub 上查看校友项目（新标签页）"
    : "View the alumni project on GitHub (opens in a new tab)";
  return (
    <header className="site-header">
      <a
        className="wordmark"
        href={home}
        aria-label={zh ? "贵阳一中" : "Guiyang No. 1 High School"}
      >
        <svg width="32" height="34" viewBox="0 0 34 36" fill="none" aria-hidden>
          <path d="M2 4v23q9 0 15 6 6-6 15-6V4L17 1Z" fill="currentColor" />
          <path
            stroke="light-dark(#fff4cd,#163f39)"
            strokeWidth="1.5"
            d="M6 16q6 0 11 4 5-4 11-4m-22 5q6 0 11 4 5-4 11-4M17 20v6M12 12l5-5 5 5"
          />
        </svg>
        <span>{zh ? "贵阳一中" : "Guiyang No. 1 High School"}</span>
      </a>
      <nav aria-label={zh ? "主导航" : "Main"}>
        <a href={home} aria-current={page === "home" ? "page" : undefined}>
          {zh ? "首页" : "Home"}
        </a>
        <TourMenu locale={locale} old={old} active={page === "tour"} />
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
        <a
          className="language"
          href={alternatePath ??
            alternateHome + (page === "home" ? "" : page + "/")}
          lang={alternate}
          hrefLang={alternate}
          aria-label={zh ? "English" : "简体中文"}
        >
          <Globe size={18} aria-hidden />
          <span>{zh ? "English" : "简体中文"}</span>
          <b aria-hidden>{zh ? "EN" : "中"}</b>
        </a>
      </div>
    </header>
  );
}
