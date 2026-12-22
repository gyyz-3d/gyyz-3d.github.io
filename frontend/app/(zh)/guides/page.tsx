import {
  CampusDiscovery,
  directoryMetadata,
} from "../../../src/ui/campus-discovery";

export const metadata = directoryMetadata("zh", false);

export default function Page() {
  return <CampusDiscovery locale="zh" old={false} />;
}
