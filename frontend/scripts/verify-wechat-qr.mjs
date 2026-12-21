import { readFileSync } from "node:fs";
import jsQR from "jsqr";
import sharp from "sharp";

export const contactUrl = readFileSync(
  new URL("./wechat-url.txt", import.meta.url),
  "utf8",
).trim();

export async function verifyWechatQr(image, label) {
  const { data, info } = await sharp(image)
    .ensureAlpha()
    .raw()
    .toBuffer({ resolveWithObject: true });
  const code = jsQR(new Uint8ClampedArray(data), info.width, info.height);
  if (!code || code.data !== contactUrl) {
    throw new Error(
      `${label}: WeChat QR code unreadable or contact URL mismatch`,
    );
  }
}
