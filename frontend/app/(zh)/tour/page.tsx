import { Tour } from "../../../src/ui/tour";

export const metadata = {
  title: "校园漫游 · 贵阳一中",
  alternates: { languages: { "zh-Hans": "/tour/", en: "/en/tour/" } },
};

export default function Page() {
  return <Tour locale="zh" />;
}
