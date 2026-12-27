import type { Locale } from "../locale";
import support from "./game-support.json" with { type: "json" };
import type { Campus } from "./guiyang-campus";

export function fragment(view: string) {
  if (view === "overview") return "";
  return view.startsWith("area-")
    ? "#zone=" + view.slice(5)
    : "#landmark=" + view;
}

export function readView(hash: string, campus: Campus) {
  // Match the whole fragment. A zone is a logical area, never a GLB filename.
  const area = campus.areas.find(({ id }) => hash === "#zone=" + id);
  if (area) return "area-" + area.id;
  return (
    campus.landmarks.find(({ id }) => hash === "#landmark=" + id)?.id ??
      "overview"
  );
}

// This is a separate static application. Keep the engine's numeric IDs private.
export function gameAddress(campus: Campus, locale: Locale, view: string) {
  if (
    campus.id !== "guiyang" || ![1, 2].includes(support.version) ||
    !support.landmarks.includes(view)
  ) return;
  return "/game/?lang=" + locale + fragment(view);
}
