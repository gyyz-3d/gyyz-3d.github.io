import { Landing } from "../../../src/ui/landing";

export const metadata = {
  title: "浏览器兼容性 · 贵阳一中",
  robots: { index: false },
  alternates: {
    languages: {
      "zh-Hans": "https://gyyz-3d.github.io/unsupported/",
      en: "https://gyyz-3d.github.io/en/unsupported/",
    },
  },
};

export default function Page() {
  return <Landing locale="zh" unsupported />;
}
