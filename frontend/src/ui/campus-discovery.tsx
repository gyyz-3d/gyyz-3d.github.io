import { AstryxRoot } from "./astryx-root";
import { SiteHeader } from "./site-header";
import { pageMetadata } from "../site-metadata";
import Image from "next/image";
import { cuishanGuide, guides } from "../content/guides";
import { campusHome, type Locale } from "../locale";
import { guidePath, localized } from "../site-urls";
import { guiyangCampus } from "../scenes/guiyang-campus";
import { oldCampus } from "../scenes/old-campus";

export function campusData(locale: Locale, old: boolean) {
  return (old ? oldCampus : guiyangCampus)(locale, (path) => path);
}

export function directoryMetadata(locale: Locale, old: boolean) {
  const zh = locale === "zh";
  const title = old
    ? zh ? "杏坛巷老校区图志 · 贵阳一中" : "Xingtan Lane · Campus guides"
    : zh
    ? "观山湖校区图志 · 贵阳一中"
    : "Guanshanhu · Campus guides";
  const description = old
    ? zh
      ? "从一中桥到老校门，浏览贵阳一中杏坛巷老校区的照片复原图、专题与分区地标。"
      : "Explore the old campus from Yizhong Bridge to the main building through illustrated guides and a directory of landmarks."
    : zh
    ? "从正本书院到丫丫湖，浏览贵阳一中观山湖校区的翠山八景、图文专题和分区地标。"
    : "Discover the Eight Views of Cuishan, illustrated guides and a directory of landmarks on the Guanshanhu campus.";
  return pageMetadata(
    locale,
    campusHome("zh", old) + "guides/",
    title,
    description,
    old ? "xingtan-memory" : "nanming-lake",
  );
}

export function CampusDiscovery({
  locale,
  old,
}: {
  locale: Locale;
  old: boolean;
}) {
  const campus = campusData(locale, old);
  const zh = locale === "zh";
  const meta = directoryMetadata(locale, old);
  const selected = guides.filter((g) =>
    g !== cuishanGuide && (g.old === null || g.old === old)
  );
  return (
    <AstryxRoot locale={locale}>
      <div className="discovery">
        <SiteHeader
          locale={locale}
          old={old}
          page="guide"
          alternatePath={campusHome(zh ? "en" : "zh", old) + "guides/"}
        />
        <main className="reading directory">
          <script
            type="application/ld+json"
            dangerouslySetInnerHTML={{
              __html: JSON.stringify({
                "@context": "https://schema.org",
                "@type": "CollectionPage",
                url: meta.alternates.canonical,
                name: meta.title,
                description: meta.description,
              }),
            }}
          />

          <p className="folio">
            {zh ? "贵阳一中 · 校园图志" : "Guiyang No. 1 · Field notes"}
          </p>
          <h1>
            {old
              ? zh ? "杏坛巷老校区" : "Xingtan Lane"
              : zh
              ? "观山湖校区"
              : "Guanshanhu Campus"}
          </h1>
          <a
            className="directory-switch"
            href={campusHome(locale, !old) + "guides/"}
          >
            {old
              ? zh ? "浏览观山湖校区" : "Explore Guanshanhu"
              : zh
              ? "浏览杏坛巷老校区"
              : "Explore Xingtan Lane"} →
          </a>
          {!old && (
            <a
              className="cuishan-feature"
              href={guidePath(locale, cuishanGuide.slug)}
            >
              <Image
                unoptimized
                loading="eager"
                width={800}
                height={420}
                src={"/guide-images/" + cuishanGuide.photos[0] + ".webp"}
                alt={zh
                  ? "正本书院前的红栏、方亭和叠水"
                  : "Red railings, a pavilion and cascades at Zhengben Academy"}
              />
              <div>
                <span className="folio">
                  {zh ? "图志专栏" : "Featured guide"} ／ 01–08
                </span>
                <h2>{cuishanGuide[locale].title}</h2>
                <p>{cuishanGuide[locale].intro}</p>
                <span className="feature-link">
                  {zh ? "看八景" : "Explore the eight views"} →
                </span>
              </div>
            </a>
          )}
          <div className="stories">
            {selected.map((g, i) => (
              <a key={g.slug} href={guidePath(locale, g.slug)}>
                <Image
                  unoptimized
                  loading={i === 0 ? "eager" : "lazy"}
                  width={800}
                  height={420}
                  src={"/guide-images/" +
                    (g.slug === "nanming-lake" ? "lake" : g.photos[0]) +
                    ".webp"}
                  alt={g[locale].title}
                />
                <span className="folio">
                  0{i + 1} ／ {old ? "XINGTAN" : "GUANSHANHU"}
                </span>
                <h2>{g[locale].title} ↗</h2>
                <p>{g[locale].intro}</p>
              </a>
            ))}
          </div>
          <h2>{zh ? "按分区找地标" : "Explore by area"}</h2>
          <p>
            {zh
              ? "展开分区，选择地标即可进入对应的 3D 视角。"
              : "Expand an area and pick a place to open its 3D view."}
          </p>
          {campus.areas.map((area) => (
            <details key={area.id}>
              <summary>
                {area.label} <small>{area.summary}</small>
              </summary>
              <div className="places">
                {campus.landmarks
                  .filter((l) => l.area === area.id)
                  .map((l) => (
                    <a
                      key={l.id}
                      href={campusHome(locale, old) + "tour/#landmark=" + l.id}
                    >
                      {l.label} ↗
                    </a>
                  ))}
              </div>
            </details>
          ))}
          <Notes locale={locale} old={old} />
        </main>
      </div>
    </AstryxRoot>
  );
}
export function Notes({
  locale,
  old,
}: {
  locale: Locale;
  old: boolean | null;
}) {
  const zh = locale === "zh";
  return (
    <aside className="notes">
      <p>
        {zh
          ? "校友开发 · 非贵阳一中官网。校园模型非等比例，仅供浏览。"
          : "Alumni project, independent of the school. The model is illustrative and not to scale."}
        {old !== false &&
          (zh
            ? " 老校区依据老照片推测复原，约为 2005 年的面貌。"
            : " The old campus is an approximation based on photos from around 2005.")}
      </p>
      <div className="places">
        {[false, true]
          .filter((v) => old === null || v === old)
          .map((v) => (
            <a
              key={String(v)}
              href={"https://github.com/gyyz-3d/gyyz-3d.github.io/blob/main/docs/" +
                (v ? "xingtan" : "guanshanhu") +
                "/references.md"}
            >
              {v
                ? zh ? "杏坛巷复原依据" : "Xingtan sources"
                : zh
                ? "观山湖建模依据"
                : "Guanshanhu sources"}
            </a>
          ))}
        <a href={localized(locale, "/privacy/")}>
          {zh ? "隐私说明" : "Privacy"}
        </a>
      </div>
    </aside>
  );
}
