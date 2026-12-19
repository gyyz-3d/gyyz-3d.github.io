import { Landing } from "../../../src/ui/landing";

export const metadata = {
  title: "Browser compatibility · Guiyang No. 1 High School",
  robots: { index: false },
  alternates: {
    languages: { "zh-Hans": "/unsupported/", en: "/en/unsupported/" },
  },
};

export default function Page() {
  return <Landing locale="en" unsupported />;
}
