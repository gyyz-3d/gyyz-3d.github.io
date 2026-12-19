import { Tour } from "../../../src/ui/tour";

export const metadata = {
  title: "Campus tour · Guiyang No. 1 High School",
  alternates: { languages: { "zh-Hans": "/tour/", en: "/en/tour/" } },
};

export default function Page() {
  return <Tour locale="en" />;
}
