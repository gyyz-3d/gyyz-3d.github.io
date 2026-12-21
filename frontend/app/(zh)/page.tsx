import { homeMetadata } from "../../src/locale";
import { Landing } from "../../src/ui/landing";
export const metadata = {
  ...homeMetadata("zh", false),
  verification: {
    google: process.env.GOOGLE_SITE_VERIFICATION || undefined,
    other: {
      ...(process.env.BING_SITE_VERIFICATION
        ? { "msvalidate.01": process.env.BING_SITE_VERIFICATION }
        : {}),
      ...(process.env.BAIDU_SITE_VERIFICATION
        ? { "baidu-site-verification": process.env.BAIDU_SITE_VERIFICATION }
        : {}),
    },
  },
};

export default function Page() {
  return <Landing locale="zh" />;
}
