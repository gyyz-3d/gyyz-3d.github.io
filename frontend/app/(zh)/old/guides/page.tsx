import {
  CampusDiscovery,
  directoryMetadata,
} from "../../../../src/ui/campus-discovery";

export const metadata = directoryMetadata("zh", true);

export default function Page() {
  return <CampusDiscovery locale="zh" old={true} />;
}
