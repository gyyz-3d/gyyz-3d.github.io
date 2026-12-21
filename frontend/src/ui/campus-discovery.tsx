import { PrivacyChoice } from "./site-analytics";
import Image from "next/image";
import { guides } from "../content/guides";
import { campusHome, homeMetadata, type Locale } from "../locale";
import { guidePath, localized } from "../site-urls";
import { guiyangCampus } from "../scenes/guiyang-campus";
import { oldCampus } from "../scenes/old-campus";

export function campusData(locale: Locale, old: boolean) {
  return (old ? oldCampus : guiyangCampus)(locale, (path) => path);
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
  const meta = homeMetadata(locale, old);
  const selected = guides.filter((g) => g.old === null || g.old === old);
  return (
    <section className="discovery" aria-labelledby="explore-title">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": !old && zh ? "WebSite" : "WebPage",
            url: meta.alternates.canonical,
            name: meta.title,
            description: meta.description,
          }),
        }}
      />
      <div className="reading">
        <p className="folio">
          {zh ? "贵阳一中 · 校园图志" : "Guiyang No. 1 · Field notes"}
        </p>
        <h2 id="explore-title">
          {old
            ? zh
              ? "杏坛巷老校区"
              : "Xingtan Lane"
            : zh
              ? "观山湖校区"
              : "Guanshanhu Campus"}
        </h2>
        <p className="deck">
          {old
            ? zh
              ? "从南明河畔的一中桥出发，沿老校门走向主楼和操场。这里的四个分区依据老照片推测复原了约 2005 年的校园。"
              : "Cross Yizhong Bridge and explore the old gate, main building and playing field in four areas reconstructed from photos of the campus around 2005."
            : zh
              ? "从南明广场到丫丫湖，沿着教学楼、运动场和生活区认识贵阳一中。下方的五个分区收录了校园模型中的全部地标。"
              : "Explore Guiyang No. 1 from Nanming Plaza to Yaya Lake. Browse the teaching buildings, sports grounds and living spaces across five areas."}
        </p>
        <div className="stories">
          {selected.map((g, i) => (
            <a key={g.slug} href={guidePath(locale, g.slug)}>
              <Image
                unoptimized
                loading="lazy"
                width={800}
                height={420}
                src={
                  "/guide-images/" +
                  (g.slug === "nanming-lake" ? "lake" : g.photos[0]) +
                  ".webp"
                }
                alt={g[locale].title}
              />
              <span className="folio">
                0{i + 1} ／ {old ? "XINGTAN" : "GUANSHANHU"}
              </span>
              <h3>{g[locale].title} ↗</h3>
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
      </div>
    </section>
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
              href={
                "https://github.com/gyyz-3d/gyyz-3d.github.io/blob/main/docs/" +
                (v ? "xingtan" : "guanshanhu") +
                "/references.md"
              }
            >
              {v
                ? zh
                  ? "杏坛巷复原依据"
                  : "Xingtan sources"
                : zh
                  ? "观山湖建模依据"
                  : "Guanshanhu sources"}
            </a>
          ))}
        <a href={localized(locale, "/privacy/")}>
          {zh ? "隐私说明" : "Privacy"}
        </a>
      </div>
      {process.env.NEXT_PUBLIC_UMAMI_WEBSITE_ID && (
        <details>
          <summary>{zh ? "可选访问统计" : "Optional analytics"}</summary>
          <p>
            {zh
              ? "允许使用 Umami Cloud 统计浏览、分享和模型加载情况，帮助改进导览。默认关闭，随时可以撤回。"
              : "Allow Umami Cloud to measure visits, shares and model loading to improve the tour. Off by default. You can withdraw at any time."}
          </p>
          <PrivacyChoice locale={locale} />
        </details>
      )}
    </aside>
  );
}
