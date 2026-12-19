import { themeInit } from "../../src/ui/theme-init";
import type { ReactNode } from "react";
import "../base.css";

export const metadata = {
  title: "Guiyang No. 1 High School · 3D Campus Tour",
  description: "Explore the Guanshanhu campus in miniature, from Nanming Gate to Yaya Lake.",
  alternates: { languages: { "zh-Hans": "/", en: "/en/" } },
};

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" data-astryx-theme="site" suppressHydrationWarning>
      <head><script dangerouslySetInnerHTML={{ __html: themeInit }} /></head>
      <body>{children}</body>
    </html>
  );
}
