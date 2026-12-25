import sharp from "sharp";
import QRCode from "qrcode";
import jsQR from "jsqr";
import { mkdir, writeFile } from "node:fs/promises";
import { guides } from "../src/content/guides.ts";
import { guidePath, origin } from "../src/site-urls.ts";
const dir = "public/guide-images/";
await mkdir(dir, { recursive: true });
for (const id of new Set(guides.flatMap((g) => g.photos))) {
  const photo = sharp("src/content/photos/" + id + ".webp");
  if ((await photo.stats()).entropy < 1) throw Error("Empty image: " + id);
  await photo
    .clone()
    .resize(800, 420)
    .webp({ quality: 82 })
    .toFile(dir + id + ".webp");
}
for (const g of guides) {
  for (const lang of ["zh", "en"]) {
    const name = dir + lang + "-" + g.slug;
    const url = origin + guidePath(lang, g.slug) + "?via=qr";
    const photo = sharp("src/content/photos/" + g.photos[0] + ".webp");
    const preview = await photo
      .resize(1200, 630)
      .jpeg({ quality: 88 })
      .toBuffer();
    await writeFile(name + ".jpg", preview);
    const qr = await QRCode.toBuffer(url, { width: 220, margin: 4 });
    const card = await sharp(preview)
      .composite([{ input: qr, gravity: "southeast" }])
      .jpeg({ quality: 90 })
      .toBuffer();
    const { data, info } = await sharp(card)
      .ensureAlpha()
      .raw()
      .toBuffer({ resolveWithObject: true });
    if (
      jsQR(new Uint8ClampedArray(data), info.width, info.height)?.data !== url
    ) {
      throw Error("Invalid card " + name);
    }
    await writeFile(name + "-card.jpg", card);
  }
}
