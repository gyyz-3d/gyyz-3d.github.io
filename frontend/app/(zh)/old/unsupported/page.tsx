import { Landing } from "../../../../src/ui/landing";

export const metadata = {
  title: "浏览器兼容性 · 贵阳一中杏坛巷老校区",
  description: "检查浏览器是否支持 3D 导览，或查看杏坛巷老校区的静态全景。",
  robots: { index: false },
  alternates: {
    languages: {
      "zh-Hans": "https://gyyz-3d.github.io/old/unsupported/",
      en: "https://gyyz-3d.github.io/en/old/unsupported/",
    },
  },
};

export default function Page() {
  return <Landing locale="zh" old unsupported />;
}
