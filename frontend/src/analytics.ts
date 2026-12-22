import { origin } from "./site-urls";
import { guides } from "./content/guides";
type EventName =
  | "page_view"
  | "share_arrival"
  | "tour_open"
  | "tour_start"
  | "tour_ready"
  | "tour_error"
  | "tour_unsupported"
  | "share_action"
  | "share_copy"
  | "share_cancel"
  | "card_save"
  | "landmark_open";
export const website = process.env.NEXT_PUBLIC_UMAMI_WEBSITE_ID;
export const preference = "campus-statistics";
let storageFailed = false;
export function choice() {
  if (storageFailed) return "blocked";
  try {
    if (navigator.doNotTrack === "1") return "dnt";
    const saved = localStorage.getItem(preference);
    if (saved === null) return "new";
    if (saved === "seen") return "seen";
    return saved === "yes" ? "yes" : "no";
  } catch {
    return "blocked";
  }
}
export function isEnabled(state: ReturnType<typeof choice> | null) {
  return state === "new" || state === "seen" || state === "yes";
}
export function allowed() {
  return (
    !!website &&
    typeof location !== "undefined" &&
    location.origin === origin &&
    isEnabled(choice())
  );
}
export function payload(name: EventName, path: string) {
  const bare = path.replace(/^\/en\//, "/");
  if (
    !/^\/(old\/)?(tour\/|guides\/|unsupported\/)?$/.test(bare) &&
    bare !== "/privacy/" &&
    !guides.some((g) => bare === "/guides/" + g.slug + "/")
  ) {
    return;
  }
  const url = origin + path;
  return {
    website,
    hostname: new URL(origin).hostname,
    url,
    referrer: "",
    title: path,
    ...(name === "page_view" ? {} : { name }),
  };
}
type Hit = NonNullable<ReturnType<typeof payload>>;
declare global {
  interface Window {
    umami?: { track: (hit: Hit) => Promise<unknown> };
  }
}
let pending: Hit[] = [];
export function saveChoice(value: "yes" | "no" | "seen") {
  try {
    localStorage.setItem(preference, value);
  } catch {
    storageFailed = true;
  }
  if (!allowed()) pending = [];
  window.dispatchEvent(new Event("campus-privacy"));
}
function send(hit: Hit) {
  try {
    void Promise.resolve(window.umami?.track(hit)).catch(() => {});
  } catch {
    /* The tracker is optional. */
  }
}
export function track(name: EventName) {
  if (!allowed()) return;
  const hit = payload(name, location.pathname);
  if (!hit) return;
  if (window.umami) send(hit);
  else if (pending.length < 30) pending.push(hit);
}
export function enable() {
  if (!allowed() || document.getElementById("campus-analytics")) return;
  const script = document.createElement("script");
  script.id = "campus-analytics";
  script.src = "https://cloud.umami.is/script.js";
  script.async = true;
  script.referrerPolicy = "no-referrer";
  script.dataset.websiteId = website;
  script.dataset.autoTrack = "false";
  script.onload = () => {
    if (allowed()) pending.forEach(send);
    pending = [];
  };
  script.onerror = () => {
    pending = [];
    script.remove();
  };
  document.head.append(script);
}
