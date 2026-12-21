import { Landing } from "../../../src/ui/landing";

export const metadata = {
  title: "Xingtan Lane · Old campus · Guiyang No. 1 High School",
  description: "Cross Yizhong Bridge to the old campus of Guiyang No. 1 High School, reconstructed from historic photos to approximate its appearance around 2005.",
  alternates: { languages: { "zh-Hans": "/old/", en: "/en/old/" } },
};

export default function Page() {
  return <Landing locale="en" old />;
}
