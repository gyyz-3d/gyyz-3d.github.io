import { homeMetadata } from "../../../../src/locale";
import { pageMetadata } from "../../../../src/site-metadata";
import { Tour } from "../../../../src/ui/tour";
export const metadata = pageMetadata(
  "zh",
  "/old/tour/",
  "杏坛巷老校区漫游 · 贵阳一中",
  homeMetadata("zh", true).description,
  "xingtan-memory",
);
export default function Page() {
  return <Tour locale="zh" old />;
}
