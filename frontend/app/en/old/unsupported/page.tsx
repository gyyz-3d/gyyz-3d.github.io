import { Landing } from "../../../../src/ui/landing";

export const metadata = {
  title: "Browser compatibility · Old campus · Guiyang No. 1 High School",
  description:
    "Check 3D support or see a static view of the old campus on Xingtan Lane.",
  robots: { index: false },
  alternates: {
    languages: {
      "zh-Hans": "https://gyyz-3d.github.io/old/unsupported/",
      en: "https://gyyz-3d.github.io/en/old/unsupported/",
    },
  },
};

export default function Page() {
  return <Landing locale="en" old unsupported />;
}
