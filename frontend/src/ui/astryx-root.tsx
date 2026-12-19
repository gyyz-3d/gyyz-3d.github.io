"use client";

import type { ReactNode } from "react";
import { InternationalizationProvider } from "@astryxdesign/core/i18n";
import { Theme } from "@astryxdesign/core/theme";
import zhCN from "@astryxdesign/core/locales/zh-CN.generated.js";
import type { Locale } from "../locale";
import { siteTheme } from "./site-theme";
// The compact runtime catalog carries every Astryx string without translator
// descriptions. Site-specific wording for Astryx-owned labels lives once here.
const messages = {
  "zh-CN": zhCN,
} as const;

const overrides = {
  en: { "@astryx.popover.close": "Close" },
  "zh-CN": { "@astryx.popover.close": "关闭" },
} as const;

export function AstryxRoot({
  locale,
  children,
}: {
  locale: Locale;
  children: ReactNode;
}) {
  const astryxLocale = locale === "zh" ? "zh-CN" : "en";

  return (
    <InternationalizationProvider
      locale={astryxLocale}
      messages={messages}
      overrides={overrides}
    >
      <Theme theme={siteTheme} mode="system">
        {children}
      </Theme>
    </InternationalizationProvider>
  );
}
