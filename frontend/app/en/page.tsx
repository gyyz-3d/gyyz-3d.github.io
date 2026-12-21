import { homeMetadata } from "../../src/locale";
import { Landing } from "../../src/ui/landing";
export const metadata = homeMetadata("en", false);

export default function Page() {
  return <Landing locale="en" />;
}
