import { Tour } from "../../../../src/ui/tour";

export const metadata = {
  title: "杏坛巷老校区漫游 · 贵阳一中",
  description:
    "重走一中桥，探索贵阳一中杏坛巷老校区。依据老照片推测复原 2005 年前后的校园。",
  alternates: { languages: { "zh-Hans": "/old/tour/", en: "/en/old/tour/" } },
};

export default function Page() {
  return <Tour locale="zh" old />;
}
