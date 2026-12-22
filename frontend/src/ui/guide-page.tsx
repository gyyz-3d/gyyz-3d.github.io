import Image from "next/image";
import { guides, guideBySlug } from "../content/guides";
import { campusLabels, campusHome, type Locale } from "../locale";
import { pageMetadata } from "../site-metadata";
import { guidePath } from "../site-urls";
import { AstryxRoot } from "./astryx-root";
import { SiteHeader } from "./site-header";
import { campusData, Notes } from "./campus-discovery";
import { ShareGuide } from "./share-guide";

export function metadataForGuide(locale: Locale, slug: string) {
  const g = guideBySlug(slug);
  return pageMetadata(
    locale,
    guidePath("zh", slug),
    locale === "zh" ? g.zh.title + " · 贵阳一中" : g.en.searchTitle,
    locale === "zh" ? g.zh.intro : (g.en.searchDescription ?? g.en.intro),
    slug,
  );
}
export function GuidePage({ locale, slug }: { locale: Locale; slug: string }) {
  const g = guideBySlug(slug);
  const zh = locale === "zh";
  const old = g.old === true;
  const meta = metadataForGuide(locale, slug);
  const campuses = [campusData(locale, false), campusData(locale, true)];
  const stops = g.stops.map((id) => {
    for (const campus of campuses) {
      const stop = campus.landmarks.find((s) => s.id === id);
      if (stop) return { ...stop, old: campus.id === "xingtan" };
    }
    throw Error("Missing landmark " + id);
  });
  return (
    <AstryxRoot locale={locale}>
      <div className="discovery">
        <SiteHeader
          locale={locale}
          page="guide"
          old={old}
          alternatePath={guidePath(zh ? "en" : "zh", slug)}
        />
        <main className="reading essay">
          <script
            type="application/ld+json"
            dangerouslySetInnerHTML={{
              __html: JSON.stringify({
                "@context": "https://schema.org",
                "@type": "WebPage",
                url: meta.alternates.canonical,
                name: meta.title,
                description: g[locale].intro,
                inLanguage: zh ? "zh-Hans" : "en",
              }),
            }}
          />
          <a className="folio" href={campusHome(locale, old) + "guides/"}>
            ← {zh ? "贵阳一中 · 校园图志" : "Guiyang No. 1 · Field notes"}
          </a>
          <h1>{g[locale].title}</h1>
          <p className="deck">{g[locale].intro}</p>
          {g.photos.map((id, i) => {
            const subject = stops.find((s) => s.id === id)!;
            const split = stops.findIndex((stop) => stop.id === g.photos[1]);
            return (
              <section key={id}>
                <figure>
                  <Image
                    unoptimized
                    src={"/guide-images/" + id + ".webp"}
                    loading={i ? "lazy" : "eager"}
                    width={800}
                    height={420}
                    alt={subject.description}
                  />
                  <figcaption>
                    {g.old === null &&
                      campusLabels(locale)[Number(subject.old)].label + " · "}
                    {subject.label} · {zh ? "模型视图" : "Model view"}
                  </figcaption>
                </figure>
                {(i === 0 ? stops.slice(0, split) : stops.slice(split)).map(
                  (s) => (
                    <div key={s.id} className="stop">
                      <h2>
                        {s.id === "spring-fruit"
                          ? zh
                            ? "观山湖 · 中心广场"
                            : "Guanshanhu · Central Square"
                          : s.id === "old-fountain"
                            ? zh
                              ? "杏坛巷 · 主楼前"
                              : "Xingtan Lane · Main building"
                            : s.label}
                      </h2>
                      <p>
                        {s.id === "spring-fruit"
                          ? zh
                            ? "红拱桥横跨水面，金色的石榴籽从果壳中露出。把视角拉远，可以看到雕塑两侧的蒲公英形喷泉。"
                            : "Look between the red bridges for golden seeds spilling from the split fruit. Zoom out to see the dandelion-shaped fountains on either side."
                          : s.description}
                      </p>
                      <a
                        href={
                          campusHome(locale, s.old) + "tour/#landmark=" + s.id
                        }
                      >
                        {zh ? "进入 3D 视角" : "Open in 3D"} ↗
                      </a>
                    </div>
                  ),
                )}
              </section>
            );
          })}
          <ShareGuide locale={locale} slug={slug} />
          <h2>{zh ? "继续探索" : "Keep exploring"}</h2>
          <div className="places">
            {guides
              .filter((x) => x !== g)
              .map((x) => (
                <a key={x.slug} href={guidePath(locale, x.slug)}>
                  {x[locale].title} ↗
                </a>
              ))}
          </div>
          <Notes locale={locale} old={g.old} />
        </main>
      </div>
    </AstryxRoot>
  );
}
