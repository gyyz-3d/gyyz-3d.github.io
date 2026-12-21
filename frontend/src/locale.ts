import { pageMetadata } from "./site-metadata";
export type Locale = "zh" | "en";

export function campusHome(locale: Locale, old: boolean) {
  return (locale === "zh" ? "/" : "/en/") + (old ? "old/" : "");
}

export function campusLabels(locale: Locale) {
  const zh = locale === "zh";
  return [
    { old: false, label: zh ? "观山湖校区" : "Guanshanhu" },
    { old: true, label: zh ? "杏坛巷老校区" : "Old campus" },
  ];
}

export function homeMetadata(locale: Locale, old: boolean) {
  const zh = locale === "zh";
  const title = old
    ? zh
      ? "杏坛巷老校区 3D 导览 · 贵阳一中"
      : "Xingtan Lane · Old campus · Guiyang No. 1 High School"
    : zh
      ? "贵阳一中 · 观山湖校区 3D 导览"
      : "Guiyang No. 1 High School · 3D Campus Tour";
  const description = old
    ? zh
      ? "重走一中桥，探索贵阳一中杏坛巷老校区。依据老照片推测复原 2005 年前后的校园。"
      : "Cross Yizhong Bridge to the old campus of Guiyang No. 1 High School, reconstructed from historic photos to approximate its appearance around 2005."
    : zh
      ? "从南明门到丫丫湖，在微缩校园中探索贵阳一中观山湖校区。"
      : "Explore the Guanshanhu campus in miniature, from Nanming Gate to Yaya Lake.";
  return pageMetadata(
    locale,
    campusHome("zh", old),
    title,
    description,
    old ? "xingtan-memory" : "nanming-lake",
  );
}
