"use client";
import { useState } from "react";
import type { Locale } from "../locale";
import { track } from "../analytics";
export function ShareGuide({ locale, slug }: { locale: Locale; slug: string }) {
  const zh = locale === "zh";
  const [message, setMessage] = useState("");
  async function share() {
    const url = location.origin + location.pathname + "?via=share";
    track("share_action");
    try {
      if (navigator.share) {
        await navigator.share({ title: document.title, url });
        return;
      }
    } catch (e) {
      if (e instanceof Error && e.name === "AbortError") {
        track("share_cancel");
        return;
      }
    }
    try {
      await navigator.clipboard.writeText(url);
      track("share_copy");
      setMessage(zh ? "链接已复制" : "Link copied");
    } catch {
      setMessage(url);
    }
  }
  return (
    <>
      <div id="share" className="places">
        <button type="button" onClick={share}>
          {zh ? "分享专题" : "Share guide"}
        </button>
        <a
          href={"/guide-images/" + locale + "-" + slug + "-card.jpg"}
          onClick={() => track("card_save")}
          download
        >
          {zh ? "保存二维码海报" : "Save QR card"}
        </a>
      </div>
      <p role="status">{message}</p>
    </>
  );
}
