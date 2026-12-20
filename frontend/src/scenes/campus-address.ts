import type { guiyangCampus } from "./guiyang-campus";

type Campus = ReturnType<typeof guiyangCampus>;

export function fragment(view: string) {
  if (view === "overview") return "";
  return view.startsWith("area-") ? "#zone=" + view.slice(5) : "#landmark=" + view;
}

export function readView(hash: string, campus: Campus) {
  // Match the whole fragment. A zone is a logical area, never a GLB filename.
  const area = campus.areas.find(({ id }) => hash === "#zone=" + id);
  if (area) return "area-" + area.id;
  return campus.landmarks.find(({ id }) => hash === "#landmark=" + id)?.id ?? "overview";
}
