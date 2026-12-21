import { homeMetadata } from "../../../src/locale";
import { Landing } from "../../../src/ui/landing";

export const metadata = homeMetadata("zh", true);

export default function Page() {
  return <Landing locale="zh" />;
}
