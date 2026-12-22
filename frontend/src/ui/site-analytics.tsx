"use client";
import { usePathname } from "next/navigation";
import {
  useCallback,
  useEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import { ShieldCheck } from "@phosphor-icons/react/dist/ssr";
import {
  choice,
  enable,
  isEnabled,
  saveChoice,
  track,
  website,
} from "../analytics";
import type { Locale } from "../locale";
export function SiteAnalytics({ locale }: { locale: Locale }) {
  const state = useSyncExternalStore(subscribe, choice, () => null);
  const enabled = !!website && isEnabled(state);
  const path = usePathname();
  const lastView = useRef("");
  useEffect(() => {
    // A preference change in this or another tab isn't a new visit.
    if (!enabled) {
      if (lastView.current !== path) lastView.current = "";
      return;
    }
    enable();
    if (lastView.current === path) return;
    lastView.current = path;
    track("page_view");
    if (path.endsWith("/unsupported/")) track("tour_unsupported");
    if (
      ["qr", "share"].includes(
        new URLSearchParams(location.search).get("via") ?? "",
      )
    ) {
      track("share_arrival");
    }
  }, [path, enabled]);
  useEffect(() => {
    function click(e: MouseEvent) {
      if (
        e.target instanceof Element && e.target.closest('a[href*="/tour/"]')
      ) {
        track("tour_open");
      }
    }
    document.addEventListener("click", click);
    return () => document.removeEventListener("click", click);
  }, []);
  return website
    ? <PrivacyNotice locale={locale} show={state === "new"} />
    : null;
}

function PrivacyNotice({ locale, show }: { locale: Locale; show: boolean }) {
  const zh = locale === "zh";
  const ref = useRef<HTMLElement>(null);
  const [leaving, setLeaving] = useState(false);

  const dismiss = useCallback((value: "yes" | "no" | "seen") => {
    const card = ref.current;
    if (!card || choice() !== "new") return;
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const from = card.getBoundingClientRect();
      const link = document
        .querySelector(".site-notice a")
        ?.getBoundingClientRect();
      const target = link && link.top >= 0 && link.bottom <= innerHeight
        ? link
        : null;
      const x = target
        ? target.left + target.width / 2 - from.left - from.width / 2
        : 0;
      const y = (target ? target.top + target.height / 2 : innerHeight) -
        from.top -
        from.height / 2;
      setLeaving(true);
      const animation = card.animate(
        [
          { transform: "translate(0,0) scale(1)", opacity: 1 },
          { transform: `translate(${x}px,${y}px) scale(0.06)`, opacity: 0 },
        ],
        {
          duration: 420,
          easing: "cubic-bezier(.45,0,.25,1)",
          fill: "forwards",
        },
      );
      animation.onfinish = animation.oncancel = () => setLeaving(false);
    }
    saveChoice(value);
  }, []);

  useEffect(() => {
    if (!show) return;
    const card = ref.current!;
    function outside(event: MouseEvent) {
      if (!card.contains(event.target as Node)) dismiss("seen");
    }
    function escape(event: KeyboardEvent) {
      if (event.key === "Escape") dismiss("seen");
    }
    function remember() {
      if (choice() === "new") saveChoice("seen");
    }
    const timer = window.setInterval(() => {
      if (!document.hidden && !card.matches(":hover, :focus-within")) {
        dismiss("seen");
      }
    }, 10000);
    document.addEventListener("click", outside);
    document.addEventListener("keydown", escape);
    window.addEventListener("pagehide", remember);
    return () => {
      clearInterval(timer);
      document.removeEventListener("click", outside);
      document.removeEventListener("keydown", escape);
      window.removeEventListener("pagehide", remember);
    };
  }, [show, dismiss]);

  if (!show && !leaving) return null;
  return (
    <aside
      ref={ref}
      className="privacy-notice"
      aria-labelledby="notice-title"
      aria-live="polite"
      inert={leaving}
    >
      <h2 id="notice-title">
        <ShieldCheck size={23} weight="duotone" aria-hidden />
        {zh ? "访问统计已开启" : "Analytics is on"}
      </h2>
      <p>
        {zh
          ? "Umami Cloud 统计访问、分享和模型加载情况。你可以随时在隐私设置中关闭。"
          : "Umami Cloud tracks visits, shares and model loading. Change this in Privacy settings."}
      </p>
      <div>
        <button type="button" onClick={() => dismiss("no")}>
          {zh ? "关闭统计" : "Turn off"}
        </button>
        <button type="button" onClick={() => dismiss("yes")}>
          {zh ? "保持开启" : "Keep on"}
        </button>
      </div>
    </aside>
  );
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
export function PrivacyChoice({ locale }: { locale: Locale }) {
  const zh = locale === "zh";
  const state = useSyncExternalStore(subscribe, choice, () => null);
  const checked = isEnabled(state);
  if (!website) {
    return (
      <span className="choice-status">{zh ? "未启用" : "Unavailable"}</span>
    );
  }
  if (state === "blocked") {
    return (
      <span role="status" className="choice-status">
        {zh ? "无法存储偏好" : "Storage blocked"}
      </span>
    );
  }
  return (
    <>
      <button
        className="privacy-switch"
        role="switch"
        type="button"
        aria-labelledby="analytics-label"
        aria-checked={checked}
        disabled={!state || state === "dnt"}
        onClick={() => saveChoice(checked ? "no" : "yes")}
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
