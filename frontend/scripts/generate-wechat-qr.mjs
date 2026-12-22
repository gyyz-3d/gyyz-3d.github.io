import { mkdir, readFile, writeFile } from "node:fs/promises";
import QRCode from "qrcode";
import sharp from "sharp";
import { contactUrl, verifyWechatQr } from "./verify-wechat-qr.mjs";

if (new URL(contactUrl).origin !== "https://u.wechat.com") {
  throw new Error("Expected a WeChat contact URL");
}

const { modules } = QRCode.create(contactUrl, { errorCorrectionLevel: "H" });
const margin = 4;
const size = modules.size + 2 * margin;
const pixels = size * Math.ceil(1024 / size);
const center = (size - 9) / 2;
const rows = [];
for (let y = 0; y < modules.size; y++) {
  for (let x = 0; x < modules.size; x++) {
    if (modules.get(y, x)) rows.push(`M${x + margin} ${y + margin}h1v1h-1z`);
  }
}

// Embed the Simple Icons WeChat mark so the SVG also works offline as an image.
const mark = await readFile(
  new URL("./wechat-logo.svg", import.meta.url),
  "utf8",
);
const svg = Buffer.from(
  `<svg xmlns="http://www.w3.org/2000/svg" width="${pixels}" height="${pixels}" viewBox="0 0 ${size} ${size}">
  <rect width="100%" height="100%" fill="white"/>
  <path d="${rows.join("")}" fill="#173F39" shape-rendering="crispEdges"/>
  <g transform="translate(${center} ${center})">
    <rect width="9" height="9" rx="1.5" fill="white"/>
    <rect x="1" y="1" width="7" height="7" rx="1.5" fill="#07C160"/>
    ${
    mark.replace("<svg ", '<svg x="1.75" y="1.75" width="5.5" height="5.5" ')
      .replace("#07C160", "white")
  }
  </g>
</svg>\n`,
);
const png = await sharp(svg).png().toBuffer();
await verifyWechatQr(png, "HD PNG");
await verifyWechatQr(
  await sharp(svg).resize(208).png().toBuffer(),
  "SVG preview",
);

const output = new URL("../public/contact/", import.meta.url);
await mkdir(output, { recursive: true });
await writeFile(new URL("wechat.svg", output), svg);
await writeFile(new URL("wechat.png", output), png);
console.log(`Verified WeChat QR preview and ${pixels}×${pixels} PNG`);
