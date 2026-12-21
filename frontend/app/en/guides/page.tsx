import {
  CampusDiscovery,
  directoryMetadata,
} from "../../../src/ui/campus-discovery";

export const metadata = directoryMetadata("en", false);

export default function Page() {
  return <CampusDiscovery locale="en" old={false} />;
}
