"use client";
import { Button } from "@astryxdesign/core/Button";
import { HStack, Stack } from "@astryxdesign/core/Stack";
import { Text } from "@astryxdesign/core/Text";
import { Footprints } from "@phosphor-icons/react/dist/ssr";
import { useEffect, useRef, useState } from "react";
import release from "../scenes/game-support.json" with { type: "json" };
import type { Locale } from "../locale";

// A v1 release embeds everything. In v2 the verified HTML names its own
// scene files. Only the game fetches those files, after the visitor enters.
const support: typeof release & { startupBytes?: Record<string, number> } =
  release;
const mib = (bytes: number) => (bytes / 1048576).toFixed(1) + " MiB";

const errors = {
  missing: ["自由探索尚未上线。", "Free exploration is not available yet."],
  server: ["游戏服务器暂时不可用。", "The game server is unavailable."],
  version: [
    "游戏版本不匹配，请稍后重试。",
    "Game version mismatch. Try again later.",
  ],
  network: [
    "连接失败或下载中断，请检查网络。",
    "Connection failed or download interrupted.",
  ],
  timeout: [
    "加载超时，请检查网络。",
    "Loading timed out. Check your connection.",
  ],
  storage: [
    "请允许浏览器使用本地缓存，并检查剩余空间。",
    "Allow site storage and check available disk space.",
  ],
};

function storageError(): never {
  throw "storage";
}

async function prepare(href: string, signal: AbortSignal) {
  async function request(path: string) {
    const res = await fetch(path, {
      signal,
      cache: "no-store",
      redirect: "error",
    });
    if (!res.ok) throw res.status === 404 ? "missing" : "server";
    return res;
  }
  const info = await (await request("/game/game-support.json")).json();
  if (
    info?.version !== support.version || info.sha256 !== support.sha256 ||
    info.bytes !== support.bytes ||
    JSON.stringify(info.landmarks) !== JSON.stringify(support.landmarks) ||
    Object.entries(support.startupBytes ?? {}).some(([id, size]) =>
      info.startupBytes?.[id] !== size
    )
  ) throw "version";

  // A scoped worker hands the verified file to a normal top-level navigation.
  // The tour stays mounted until the verified entry page is ready.
  if (!navigator.serviceWorker || !window.caches) throw "storage";
  const registration = await navigator.serviceWorker.register(
    "/roam-worker.js",
    { scope: "/game/" },
  ).catch(storageError);
  if (registration.active?.state !== "activated") {
    const worker = registration.installing ?? registration.waiting ??
      registration.active;
    if (!worker) throw "storage";
    await new Promise<void>((resolve, reject) => {
      const changed = () => {
        if (worker.state === "activated") resolve();
        if (worker.state === "redundant") reject("storage");
      };
      signal.addEventListener("abort", () => reject(signal.reason), {
        once: true,
      });
      worker.addEventListener("statechange", changed, { signal });
      changed();
    });
  }
  const cache = await caches.open("campus-roam-v1").catch(storageError);
  signal.throwIfAborted();
  const cached = await cache.match("/game/").catch(storageError);
  if (cached?.headers.get("X-Game-Digest") !== support.sha256) {
    const response = await request("/game/");
    const bytes = await response.arrayBuffer();
    if (bytes.byteLength !== support.bytes) throw "network";
    const digest = await crypto.subtle.digest("SHA-256", bytes);
    const hash = Array.from(
      new Uint8Array(digest),
      (b) => b.toString(16).padStart(2, "0"),
    ).join("");
    if (hash !== support.sha256) throw "version";
    signal.throwIfAborted();
    await cache.put(
      "/game/",
      new Response(bytes, {
        headers: {
          "Content-Type": "text/html; charset=utf-8",
          "X-Game-Digest": hash,
        },
      }),
    ).catch(storageError);
  }
  signal.throwIfAborted();
  await cache.put(href.split("#")[0], new Response(String(Date.now()))).catch(
    storageError,
  );
}

export function GameEntry(
  { locale, href, place }: {
    locale: Locale;
    href: string;
    place?: { id: string; label: string };
  },
) {
  const zh = locale === "zh";
  const startup = support.startupBytes?.[place?.id ?? "default"];
  const file = mib(support.bytes);
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLAnchorElement>(null);
  const pending = useRef<AbortController | null>(null);
  const [status, setStatus] = useState<"idle" | "busy" | keyof typeof errors>(
    "idle",
  );
  useEffect(() => {
    function restore(event: PageTransitionEvent) {
      if (event.persisted) {
        pending.current = null;
        setStatus("idle");
        dialog.current?.close();
      }
    }
    window.addEventListener("pageshow", restore);
    return () => {
      window.removeEventListener("pageshow", restore);
      pending.current?.abort();
    };
  }, []);
  const busy = status === "busy";
  const title = place
    ? (zh ? "从这里自由探索" : "Explore from here")
    : (zh ? "自由探索" : "Free roam");
  function cancel() {
    pending.current?.abort();
    pending.current = null;
    setStatus("idle");
    dialog.current?.close();
    trigger.current?.focus({ preventScroll: true });
  }
  async function start() {
    if (pending.current) return;
    const controller = new AbortController();
    pending.current = controller;
    setStatus("busy");
    const timer = setTimeout(() => {
      if (pending.current === controller) {
        controller.abort();
        pending.current = null;
        setStatus("timeout");
      }
    }, 120000);
    try {
      await prepare(href, controller.signal);
      if (!controller.signal.aborted) window.location.assign(href);
    } catch (error) {
      if (controller.signal.aborted) return;
      pending.current = null;
      setStatus(
        typeof error === "string" && Object.hasOwn(errors, error)
          ? error as keyof typeof errors
          : "network",
      );
    } finally {
      clearTimeout(timer);
    }
  }
  return (
    <>
      <a
        ref={trigger}
        href={href}
        className="viewer-game"
        aria-haspopup="dialog"
        onClick={(e) => {
          e.preventDefault();
          dialog.current?.showModal();
        }}
      >
        <Footprints size={17} aria-hidden />
        {title}
      </a>
      <dialog
        ref={dialog}
        className="game-confirm"
        aria-label={title}
        onCancel={(e) => {
          e.preventDefault();
          cancel();
        }}
      >
        <Stack gap={3}>
          <Text type="supporting" color="secondary">{title}</Text>
          <Text as="h2" size="xl" weight="semibold">
            {place?.label ?? (zh ? "一号门外" : "Outside Gate 1")}
          </Text>
          <Text>
            {place
              ? (zh
                ? "以第一人称从这里出发。游戏中可随时返回此站导览。"
                : "Start here in first person. You can return to this tour stop from the game.")
              : (zh
                ? "以第三人称出发，不记录出发地。如需从南明门以第一人称出发，请从该站导览进入。"
                : "Start in third person without a saved starting point. For a first-person start at Nanming Gate, enter from its tour stop.")}
          </Text>
          <Stack gap={1}>
            <Text type="label">
              {startup
                ? (zh
                  ? `启动共 ${mib(startup)}，含 ${file} 入口文件`
                  : `${mib(startup)} to start, including the ${file} game page`)
                : (zh ? `游戏文件 ${file}` : `Game file ${file}`)}
            </Text>
            <Text type="supporting" color="secondary">
              {startup && (zh
                ? "其他场景随移动按需加载。"
                : "Other scenes load as you move. ")}
              {zh
                ? "首次进入建议使用 Wi-Fi。实际流量取决于压缩和缓存。"
                : "Use Wi-Fi on your first visit. Data usage depends on compression and caching."}
            </Text>
          </Stack>
          <output role="status">
            {busy
              ? (zh
                ? "正在检查版本并加载游戏…"
                : "Checking and loading the game…")
              : status !== "idle"
              ? errors[status][zh ? 0 : 1]
              : null}
          </output>
          <HStack gap={2} hAlign="end">
            <Button
              size="lg"
              variant="ghost"
              label={zh ? "取消" : "Cancel"}
              onClick={cancel}
            />
            <Button
              size="lg"
              variant="primary"
              isDisabled={busy}
              label={status === "idle" || busy
                ? (zh ? "进入游戏" : "Enter game")
                : (zh ? "重试" : "Retry")}
              onClick={start}
            />
          </HStack>
        </Stack>
      </dialog>
    </>
  );
}
