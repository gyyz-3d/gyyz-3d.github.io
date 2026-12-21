import {
  CampusDiscovery,
  directoryMetadata,
} from "../../../../src/ui/campus-discovery";

export const metadata = directoryMetadata("en", true);

export default function Page() {
  return <CampusDiscovery locale="en" old={true} />;
}
