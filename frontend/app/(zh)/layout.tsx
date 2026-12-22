import { SiteAnalytics } from "../../src/ui/site-analytics";
import { themeInit } from "../../src/ui/theme-init";
import type { ReactNode } from "react";
import "../base.css";

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="zh-Hans" data-astryx-theme="site" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeInit }} />
      </head>
      <body>
        {children}
        <SiteAnalytics locale="zh" />
      </body>
    </html>
  );
}
