import { guides } from "../../../../src/content/guides";
import { GuidePage, metadataForGuide } from "../../../../src/ui/guide-page";
export function generateStaticParams() {
  return guides.map(({ slug }) => ({ slug }));
}
type Props = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: Props) {
  return metadataForGuide("zh", (await params).slug);
}
export default async function Page({ params }: Props) {
  return <GuidePage locale="zh" slug={(await params).slug} />;
}
