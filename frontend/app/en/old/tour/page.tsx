import { homeMetadata } from "../../../../src/locale";
import { pageMetadata } from "../../../../src/site-metadata";
import { Tour } from "../../../../src/ui/tour";
export const metadata = pageMetadata(
  "en",
  "/old/tour/",
  "Old campus tour · Guiyang No. 1 High School",
  homeMetadata("en", true).description,
  "xingtan-memory",
);
export default function Page() {
  return <Tour locale="en" old />;
}
