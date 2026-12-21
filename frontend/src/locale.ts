export type Locale = "zh" | "en";

export function campusHome(locale: Locale, old: boolean) {
  return (locale === "zh" ? "/" : "/en/") + (old ? "old/" : "");
}
