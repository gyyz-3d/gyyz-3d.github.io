import { homeMetadata } from "../../../../src/locale";
import { pageMetadata } from "../../../../src/site-metadata";
import { Tour } from "../../../../src/ui/tour";
export const metadata = pageMetadata(
  "en",
  "/old/tour/",
  "Xingtan Lane · 3D Campus Tour",
  homeMetadata("en", true).description,
  "xingtan-memory",
);
export default function Page() {
  return <Tour locale="en" old />;
}
