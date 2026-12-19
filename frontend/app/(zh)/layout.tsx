import { themeInit } from "../../src/ui/theme-init";
import type { ReactNode } from "react";
import "../base.css";

export const metadata = {
  title: "贵阳一中 · 观山湖校区 3D 导览",
  description: "从南明门到丫丫湖，在微缩校园中探索贵阳一中观山湖校区。",
  alternates: { languages: { "zh-Hans": "/", en: "/en/" } },
};

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="zh-Hans" data-astryx-theme="site" suppressHydrationWarning>
      <head><script dangerouslySetInnerHTML={{ __html: themeInit }} /></head>
      <body>{children}</body>
    </html>
  );
}
