import { Landing } from "../../../src/ui/landing";

export const metadata = {
  title: "Browser compatibility · Guiyang No. 1 High School",
  robots: { index: false },
  alternates: {
    languages: {
      "zh-Hans": "https://gyyz-3d.github.io/unsupported/",
      en: "https://gyyz-3d.github.io/en/unsupported/",
    },
  },
};

export default function Page() {
  return <Landing locale="en" unsupported />;
}
