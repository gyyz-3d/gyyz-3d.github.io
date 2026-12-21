import { Tour } from "../../../../src/ui/tour";

export const metadata = {
  title: "Old campus tour · Guiyang No. 1 High School",
  description:
    "Cross Yizhong Bridge to the old campus of Guiyang No. 1 High School, reconstructed from historic photos to approximate its appearance around 2005.",
  alternates: { languages: { "zh-Hans": "/old/tour/", en: "/en/old/tour/" } },
};

export default function Page() {
  return <Tour locale="en" old />;
}
