import { homeMetadata } from "../../../src/locale";
import { pageMetadata } from "../../../src/site-metadata";
import { Tour } from "../../../src/ui/tour";
export const metadata = pageMetadata(
  "zh",
  "/tour/",
  "校园漫游 · 贵阳一中",
  homeMetadata("zh", false).description,
  "nanming-lake",
);
export default function Page() {
  return <Tour locale="zh" />;
}
