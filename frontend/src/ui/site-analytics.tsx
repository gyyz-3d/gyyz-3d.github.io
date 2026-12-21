"use client";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { allowed, enable, preference, track, website } from "../analytics";
import type { Locale } from "../locale";
export function SiteAnalytics() {
  const path = usePathname();
  const last = useRef("");
  useEffect(() => {
    if (last.current === path) return;
    last.current = path;
    enable();
    track("page_view");
    if (path.endsWith("/unsupported/")) track("tour_unsupported");
    if (
      ["qr", "share"].includes(
        new URLSearchParams(location.search).get("via") ?? "",
      )
    )
      track("share_arrival");
  }, [path]);
  useEffect(() => {
    function click(e: MouseEvent) {
      if (e.target instanceof Element && e.target.closest('a[href*="/tour/"]'))
        track("tour_open");
    }
    document.addEventListener("click", click);
    return () => document.removeEventListener("click", click);
  }, []);
  return null;
}
export function PrivacyChoice({ locale }: { locale: Locale }) {
  const [notice, setNotice] = useState("");
  const zh = locale === "zh";
  function update(value: string) {
    try {
      const previouslyAllowed = allowed();
      localStorage.setItem(preference, value);
      if (value === "yes" && navigator.doNotTrack === "1") {
        setNotice(
          zh
            ? "浏览器已开启「请勿跟踪」，统计仍关闭。"
            : "Do Not Track is enabled. Analytics stays off.",
        );
        return;
      }
      if (!previouslyAllowed && allowed()) {
        enable();
        track("page_view");
      }
      setNotice(
        value === "yes"
          ? zh
            ? "已允许统计。"
            : "Analytics allowed."
          : zh
            ? "统计已关闭。"
            : "Analytics disabled.",
      );
    } catch {
      setNotice(zh ? "浏览器阻止了本地存储。" : "Storage is blocked.");
    }
  }
  if (!website)
    return (
      <p>{zh ? "本站当前未配置访问统计。" : "Analytics is not configured."}</p>
    );
  return (
    <>
      <div className="places">
        <button onClick={() => update("yes")}>
          {zh ? "允许统计" : "Allow analytics"}
        </button>
        <button onClick={() => update("no")}>
          {zh ? "关闭统计" : "Disable analytics"}
        </button>
      </div>
      <p role="status">{notice}</p>
    </>
  );
}
