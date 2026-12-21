import { homeMetadata } from "../../src/locale";
import { themeInit } from "../../src/ui/theme-init";
import type { ReactNode } from "react";
import "../base.css";

export const metadata = homeMetadata("en", false);

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" data-astryx-theme="site" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeInit }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
