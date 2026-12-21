"use client";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState, useSyncExternalStore } from "react";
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
// Read the saved choice after hydration and keep open tabs in sync.
function subscribe(notify: () => void) {
  window.addEventListener("storage", notify);
  window.addEventListener("campus-privacy", notify);
  return () => {
    window.removeEventListener("storage", notify);
    window.removeEventListener("campus-privacy", notify);
  };
}
function choice() {
  if (navigator.doNotTrack === "1") return "dnt";
  try {
    return localStorage.getItem(preference) === "yes" ? "yes" : "no";
  } catch {
    return "blocked";
  }
}
export function PrivacyChoice({ locale }: { locale: Locale }) {
  const zh = locale === "zh";
  const state = useSyncExternalStore(subscribe, choice, () => null);
  const checked = state === "yes";
  const [blocked, setBlocked] = useState(false);
  function toggle() {
    try {
      localStorage.setItem(preference, checked ? "no" : "yes");
    } catch {
      setBlocked(true);
      return;
    }
    window.dispatchEvent(new Event("campus-privacy"));
    if (!checked && allowed()) {
      enable();
      track("page_view");
    }
  }
  if (!website)
    return (
      <span className="choice-status">{zh ? "未启用" : "Unavailable"}</span>
    );
  if (blocked || state === "blocked")
    return (
      <span role="status" className="choice-status">
        {zh ? "无法存储偏好" : "Storage blocked"}
      </span>
    );
  return (
    <>
      <button
        className="privacy-switch"
        role="switch"
        type="button"
        aria-labelledby="analytics-label"
        aria-checked={checked}
        disabled={!state || state === "dnt"}
        onClick={toggle}
      >
        <span>{checked ? (zh ? "已开启" : "On") : zh ? "已关闭" : "Off"}</span>
      </button>
      {state === "dnt" && (
        <p className="choice-reason">
          {zh ? "浏览器已开启「请勿跟踪」。" : "Do Not Track is enabled."}
        </p>
      )}
      <noscript>
        {zh ? "统计需要 JavaScript。" : "Analytics requires JavaScript."}
      </noscript>
    </>
  );
}
