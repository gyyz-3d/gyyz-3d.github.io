import { homeMetadata } from "../../../src/locale";
import { pageMetadata } from "../../../src/site-metadata";
import { Tour } from "../../../src/ui/tour";
export const metadata = pageMetadata(
  "en",
  "/tour/",
  "Campus tour · Guiyang No. 1 High School",
  homeMetadata("en", false).description,
  "nanming-lake",
);
export default function Page() {
  return <Tour locale="en" />;
}
