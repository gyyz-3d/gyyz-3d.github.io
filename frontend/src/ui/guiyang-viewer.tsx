"use client";

import { Button } from "@astryxdesign/core/Button";
import { IconButton } from "@astryxdesign/core/IconButton";
import { ProgressBar } from "@astryxdesign/core/ProgressBar";
import { HStack, Stack } from "@astryxdesign/core/Stack";
import { Text } from "@astryxdesign/core/Text";
import { Toolbar } from "@astryxdesign/core/Toolbar";
import {
  ArrowClockwise,
  ArrowCounterClockwise,
  Basketball,
  BridgeIcon,
  CaretLeft,
  CaretRight,
  CubeFocus,
  DoorOpen,
  GlobeHemisphereEast,
  GraduationCap,
  MagnifyingGlassMinus,
  MagnifyingGlassPlus,
  PersonSimpleWalk,
  Racquet,
  SoccerBall,
  TreeEvergreen,
} from "@phosphor-icons/react/dist/ssr";
import {
  type ReactNode,
  useEffect,
  useEffectEvent,
  useRef,
  useState,
} from "react";
import type { Campus } from "../scenes/guiyang-campus";
import type { CampusViewer, ViewerProgress } from "../scenes/graphics";
import { type GroundPoint, plazaStart } from "../scenes/plaza-ground";
import type { WalkHint } from "../scenes/plaza-walk";
import type { WalkQuality } from "../scenes/walk-quality";
import { PlazaControls, WalkNotice } from "./plaza-controls";
import { fragment, readView } from "../scenes/campus-address";
import { track } from "../analytics";
import { type AlternateLabels, TourTools } from "./tour-tools";
import type { Locale } from "../locale";

const pinsPreference = "campus-show-pins";
const areaIcons: Record<string, typeof GraduationCap> = {
  study: GraduationCap,
  intl: GlobeHemisphereEast,
  east: SoccerBall,
  life: TreeEvergreen,
  west: Basketball,
  river: BridgeIcon,
  class: GraduationCap,
  field: SoccerBall,
  hall: Basketball,
};
const angles = ["closeup", "yard", "gate"] as const;
type Angle = (typeof angles)[number];
const angleIcons = {
  closeup: MagnifyingGlassPlus,
  yard: Racquet,
  gate: DoorOpen,
};
type Status = "idle" | "loading" | "ready" | "lost" | "failed";

const copy = {
  en: {
    stage:
      "Interactive 3D model of Guiyang No. 1 High School. Use arrow keys to rotate.",
    hint: "Drag to orbit · Zoom in to explore an area",
    keys: "Arrow keys rotate · + / − zoom",
    note: "Prototype illustration · not to scale",
    historicNote:
      "Xingtan Lane, c. 2005 · Approximation based on historic photos",
    walk: "Walk in Central Square",
    walking: "Central Square walk. WASD or tap to walk, drag to look around.",
    tools: "3D view controls",
    zoomIn: "Zoom in",
    zoomOut: "Zoom out",
    left: "Rotate left",
    right: "Rotate right",
    reset: "Reset view",
    restore: "Original angle",
    areas: "Campus areas",
    tour: "Nearby landmarks",
    signage:
      "Grades follow the campus map. Lettering follows Dezhong’s facade. Positions are approximate.",
    back: "Area view",
    home: "Back to campus overview",
    explore:
      "Select a yellow dot or zoom in on a landmark to explore. Zoom out to go back.",
    previous: "Previous stop",
    next: "Next stop",
    loading: "Preparing the viewer…",
    download: "Downloading model",
    decode: "Reading model…",
    render: "Rendering first frame…",
    detailFailed: "Showing simplified view. Details couldn’t load.",
    retry: "Retry",
    ready: "3D model ready.",
    lost: "3D view lost — showing the poster.",
    failed: "The 3D model could not be loaded — showing the poster.",
  },
  zh: {
    stage: "贵阳一中交互式 3D 模型。可用方向键旋转。",
    hint: "拖动旋转 · 滚轮或双指放大进入分区",
    keys: "方向键旋转 · + / − 缩放",
    note: "示意图 · 非按比例",
    historicNote: "杏坛巷老校区 · 约 2005 年 · 依据老照片推测复原",
    walk: "广场步行",
    walking: "中心广场自由步行。WASD 或点击地面行走，拖动看景。",
    tools: "3D 视图控制",
    zoomIn: "放大",
    zoomOut: "缩小",
    left: "向左旋转",
    right: "向右旋转",
    reset: "重置视图",
    restore: "还原视角",
    areas: "校园分区",
    tour: "附近景点",
    signage: "年级按校图标注，楼名样式参照德忠楼实拍，位置为示意。",
    back: "返回分区",
    home: "返回校园全景",
    explore: "点击黄点或对准地标放大，查看下一级地点。缩小可返回。",
    previous: "上一站",
    next: "下一站",
    loading: "正在准备查看器…",
    download: "正在下载模型",
    decode: "正在解析模型…",
    render: "正在绘制首帧…",
    detailFailed: "近景加载失败，仍可浏览简化模型。",
    retry: "重试",
    ready: "3D 模型已就绪。",
    lost: "3D 视图已丢失，已显示海报图。",
    failed: "3D 模型加载失败，已显示海报图。",
  },
} as const;

export function GuiyangViewer({
  locale,
  campus,
  alternate,
  unsupported,
}: {
  locale: Locale;
  campus: Campus;
  alternate: AlternateLabels;
  unsupported: string;
}) {
  const t = copy[locale === "zh" ? "zh" : "en"];
  const [walking, setWalking] = useState(false);
  const [locked, setLocked] = useState(false);
  const [quality, setQuality] = useState<WalkQuality>("auto");
  const [notice, setNotice] = useState<WalkHint>();
  const noticeTimer = useRef<number | undefined>(undefined);
  function hint(reason: WalkHint) {
    window.clearTimeout(noticeTimer.current);
    setNotice(reason);
    noticeTimer.current = window.setTimeout(() => setNotice(undefined), 2600);
  }
  function leaveWalk() {
    setNotice(undefined);
    setWalking(false);
    setLocked(false);
  }
  const [enabled, setEnabled] = useState(false);
  const [pinsVisible, setPinsVisible] = useState(true);
  const [status, setStatus] = useState<Status>("idle");
  const [progress, setProgress] = useState<ViewerProgress>();
  const [detail, setDetail] = useState<"idle" | "loading" | "ready" | "failed">(
    "idle",
  );
  const [view, setView] = useState<string>(campus.overview.id);
  const [angle, setAngle] = useState<Angle | null>(null);
  const index = campus.landmarks.findIndex((item) => item.id === view);
  const selected = campus.landmarks[index];
  const parent = campus.landmarks.find((item) => item.id === selected?.parent);
  const entrance = angle === "gate" ? selected?.gate : undefined;
  const backLabel = parent
    ? (locale === "zh" ? "返回" : "Back to ") + parent.label
    : selected
    ? t.back
    : t.home;

  const region = campus.areas.find((a) =>
    selected ? selected.area === a.id : view === "area-" + a.id
  );
  const stage = useRef<HTMLDivElement>(null);
  const places = useRef<HTMLDivElement>(null);
  const session = useRef<{
    abort: AbortController;
    request: number;
    viewer?: CampusViewer;
  }>(null);
  const id = (name: string) => `campus${campus.id}-${name}`;

  function togglePins() {
    const visible = !pinsVisible;
    setPinsVisible(visible);
    try {
      localStorage.setItem(pinsPreference, String(visible));
    } catch {
      // The toggle still works for this visit when storage is unavailable.
    }
  }

  // Track what the renderer has consumed separately from the browser URL.
  const applied = useRef("overview");
  const syncLanguage = (hash: string) => {
    const language = document.querySelector<HTMLAnchorElement>(
      ".tour-page a.language",
    );
    if (language) language.hash = hash;
  };
  const syncAddress = (name: string) => {
    applied.current = name;
    const hash = fragment(name);
    if (location.hash !== hash) {
      history.pushState(
        history.state,
        "",
        location.pathname + location.search + hash,
      );
    }
    syncLanguage(hash);
  };

  const release = () => {
    window.clearTimeout(noticeTimer.current);
    const current = session.current;
    session.current = null;
    if (!current) return false;
    current.abort.abort();
    void current.viewer?.dispose();
    return true;
  };

  const teardown = () => {
    release();
    leaveWalk();
    setQuality("auto");
    setStatus("idle");
    setProgress(undefined);
    setDetail("idle");
    setAngle(null);
    setView(campus.overview.id);
  };

  // The caption, retry row and viewport can all change the available list
  // space after selection. Keep the active button inside that space.
  useEffect(() => {
    const list = places.current;
    if (!list || status !== "ready") return;
    const active = list.querySelector<HTMLElement>('[aria-current="true"]');
    if (!active) {
      list.scrollTo(0, 0);
      return;
    }
    const reveal = () => {
      active.scrollIntoView({
        block: "nearest",
        inline: "center",
        behavior: "instant",
      });
    };
    reveal();
    const observer = new ResizeObserver(reveal);
    observer.observe(list);
    observer.observe(active);
    return () => observer.disconnect();
  }, [view, status, walking]);

  const visit = async (name: string, landing?: GroundPoint) => {
    const current = session.current;
    if (!current?.viewer) return;
    leaveWalk();
    const destination = campus.landmarks.find((item) => item.id === name);
    if (!destination) return current.viewer.reset();

    // Same-zone selections may share a fetch but only the latest owns the UI.
    const request = ++current.request;
    const active = () =>
      current === session.current && current.request === request;
    syncAddress(name);
    setView(name);
    setAngle(null);
    setDetail("loading");
    if (detail !== "loading" || selected?.zone !== destination.zone) {
      setProgress(undefined);
    }
    try {
      await current.viewer.focus(destination, (update) => {
        if (active()) setProgress(update);
      }, !!landing);
      if (active()) {
        if (landing) setWalking(current.viewer.startWalk(landing));
        track("landmark_open");
        setDetail("ready");
      }
    } catch {
      if (active()) setDetail("failed");
    }
  };

  const reframe = (key: Angle) => () => {
    const pose = selected?.[key];
    if (!pose || detail !== "ready") return;
    const child = campus.landmarks.find(
      (item) =>
        item.parent === selected.id &&
        item.target.every((n, i) => n === pose.target[i]),
    );
    if (child) return void visit(child.id);
    session.current?.viewer?.reframe(angle === key ? selected : pose);
    setAngle(angle === key ? null : key);
  };

  const enterArea = (area: string) => {
    const current = session.current;
    const destination = campus.areas.find((item) => item.id === area);
    if (!current?.viewer || !destination) return;
    current.request++;
    syncAddress("area-" + area);
    leaveWalk();
    current.viewer.survey(area, destination.pose);
    setView("area-" + area);
    setDetail("idle");
    setAngle(null);
    setProgress(undefined);
  };

  const navigate = useEffectEvent((name: string) => {
    if (name.startsWith("area-")) enterArea(name.slice(5));
    else void visit(name);
  });

  const restore = useEffectEvent(() => {
    const name = readView(location.hash, campus);
    if (location.hash !== fragment(name)) {
      history.replaceState(
        history.state,
        "",
        location.pathname + location.search,
      );
    }
    syncLanguage(fragment(name));
    if (!session.current?.viewer || applied.current === name) return;
    navigate(name);
  });

  const start = useEffectEvent(async () => {
    const host = stage.current;
    if (!host) return;
    // Consume the early request once. A remount starts with a fresh signal.
    const overview = window.campusOverview;
    delete window.campusOverview;
    const abort = overview?.abort ?? new AbortController();
    const current: NonNullable<typeof session.current> = { abort, request: 0 };
    session.current = current;
    setEnabled(true);
    track("tour_start");
    setStatus("loading");
    try {
      const graphics = await import("../scenes/graphics");
      if (abort.signal.aborted) return;
      try {
        current.viewer = await graphics.openCampusViewer(
          host,
          overview?.response ?? campus.model,
          abort.signal,
          () => {
            if (session.current !== current) return;
            teardown();
            setStatus("lost");
          },
          (update) => {
            if (session.current === current) setProgress(update);
          },
          () => {
            if (session.current !== current) return;
            syncAddress("overview");
            current.request++;
            places.current?.scrollTo(0, 0);
            // Home/0 can remove a focused close-up button from the stage.
            if (host.contains(document.activeElement)) {
              host.focus({ preventScroll: true });
            }
            setView(campus.overview.id);
            setAngle(null);
            setDetail("idle");
            setProgress(undefined);
          },
          navigate,
          [
            ...campus.areas.map(({ id, anchor }) => ({
              id,
              anchor,
              element: host.querySelector<HTMLButtonElement>(
                `[data-pin="${id}"]`,
              )!,
            })),
            ...campus.landmarks.map(({ id, anchor, area, parent }) => ({
              id,
              anchor,
              area,
              parent,
              element: host.querySelector<HTMLButtonElement>(
                `[data-landmark="${id}"]`,
              )!,
            })),
          ],
          campus.id,
          {
            land: (point) => {
              if (session.current === current) void visit("entrance", point);
            },
            locked: setLocked,
            hint,
          },
        );
      } catch (error) {
        if (abort.signal.aborted) return;
        if (error instanceof graphics.GraphicsUnavailable) {
          window.location.replace(unsupported);
          return;
        }
        track("tour_error");
        setStatus("failed");
        return;
      }
      if (session.current !== current) {
        void current.viewer.dispose();
        return;
      }
      try {
        setPinsVisible(localStorage.getItem(pinsPreference) !== "false");
      } catch {
        // Keep the default if the browser blocks storage.
      }
      track("tour_ready");
      setStatus("ready");
      restore();
    } catch {
      abort.abort();
      if (session.current !== current) return;
      track("tour_error");
      setStatus("failed");
    }
  });

  const step = (direction: number) => {
    if (region && !selected) {
      const local = campus.landmarks.filter((item) => item.area === region.id);
      void visit((direction > 0 ? local[0] : local[local.length - 1]).id);
      return;
    }
    const count = campus.landmarks.length + 1;
    const next = (index + 1 + direction + count) % count;
    void visit(next ? campus.landmarks[next - 1].id : campus.overview.id);
  };

  useEffect(() => {
    const enable = () => void start();
    const onAddress = () => restore();
    syncLanguage(fragment(readView(location.hash, campus)));
    window.addEventListener("popstate", onAddress);
    window.addEventListener("hashchange", onAddress);
    if (document.documentElement.dataset.campusReady) enable();
    else window.addEventListener("campus-ready", enable, { once: true });
    return () => {
      window.removeEventListener("campus-ready", enable);
      window.removeEventListener("popstate", onAddress);
      window.removeEventListener("hashchange", onAddress);
      release();
    };
  }, [campus]);

  const tool = (
    label: string,
    icon: ReactNode,
    act: (viewer: CampusViewer) => void,
  ) => (
    <IconButton
      variant="ghost"
      className="viewer-tool"
      label={label}
      tooltip={label}
      icon={icon}
      isDisabled={status !== "ready"}
      onClick={() => {
        const viewer = session.current?.viewer;
        if (viewer) act(viewer);
      }}
    />
  );

  const loading = status === "loading" || detail === "loading";
  const phase = progress ? t[progress.phase] : t.loading;
  const message = status === "idle" ? "" : loading ? phase : t[status];
  const interactive = status === "loading" || status === "ready";

  return (
    <div className="viewer-content">
      <div
        className="viewer-body"
        data-walking={walking || undefined}
        data-status={status}
        data-view={view}
        data-detail-status={detail}
      >
        <div
          ref={stage}
          className="viewer-stage"
          tabIndex={0}
          role="group"
          aria-label={walking ? t.walking : t.stage}
          aria-describedby={walking ? undefined : `${id("hint")} ${id("keys")}`}
        >
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            className="viewer-poster"
            src={enabled ? campus.poster : undefined}
            alt={campus.alt}
            decoding="async"
          />
          <Stack
            className="viewer-pins"
            hidden={!pinsVisible || walking}
            gap={0}
            role="group"
            aria-label={region ? t.tour : t.areas}
          >
            {campus.areas.map((area) => (
              <Button
                key={area.id}
                variant="ghost"
                size="lg"
                label={area.label}
                aria-label={area.label}
                className="viewer-pin"
                data-caption={area.label}
                data-pin={area.id}
                onClick={() => {
                  stage.current?.focus({ preventScroll: true });
                  enterArea(area.id);
                }}
              />
            ))}
            {campus.landmarks.map((item) => (
              <Button
                key={"stop-" + item.id}
                variant="ghost"
                size="lg"
                label={item.label}
                aria-label={item.label}
                className="viewer-pin"
                data-caption={item.pinLabel ?? item.label}
                data-grade={item.pinLabel ? "" : undefined}
                data-landmark={item.id}
                data-dorm={item.id.startsWith("dorm-")
                  ? item.id.slice(5)
                  : undefined}
                onClick={() => {
                  stage.current?.focus({ preventScroll: true });
                  void visit(item.id);
                }}
              />
            ))}
          </Stack>
          {walking && (
            <PlazaControls
              locale={locale}
              quality={quality}
              locked={locked}
              onLock={() => session.current?.viewer?.toggleLock()}
              onQuality={(q) => {
                setQuality(q);
                session.current?.viewer?.setQuality(q);
                stage.current?.focus({ preventScroll: true });
              }}
              onExit={() => {
                session.current?.viewer?.endWalk();
                leaveWalk();
              }}
            />
          )}
          {notice && <WalkNotice locale={locale} reason={notice} />}
          {!walking && campus.id === "guiyang" && status === "ready" &&
            !loading &&
            (view === "overview" || view === "area-study" ||
              view === "entrance" || view === "admin") &&
            (
              <button
                type="button"
                data-walk-start=""
                onClick={() => void visit("entrance", plazaStart)}
              >
                <PersonSimpleWalk size={21} weight="bold" aria-hidden="true" />
                {t.walk}
              </button>
            )}
          {!walking && region && (
            <Button
              variant="secondary"
              size="lg"
              className="viewer-back"
              data-back={parent ? "parent" : selected ? "area" : "overview"}
              label={backLabel}
              aria-label={backLabel}
              icon={<CaretLeft aria-hidden="true" size={18} />}
              onClick={() => {
                stage.current?.focus({ preventScroll: true });
                if (parent) void visit(parent.id);
                else if (selected) enterArea(selected.area);
                else session.current?.viewer?.reset();
              }}
            >
              <Text>{backLabel}</Text>
            </Button>
          )}
          {!walking && detail === "ready" &&
            selected &&
            angles.map((key) => {
              const pose = selected[key];
              if (!pose) return null;
              const active = angle === key;
              const label = active ? t.restore : pose.label;
              const Icon = active
                ? MagnifyingGlassMinus
                : key === "yard" && campus.id === "xingtan"
                ? CubeFocus
                : angleIcons[key];
              return (
                <Button
                  key={key}
                  size="lg"
                  variant="secondary"
                  className="viewer-closeup"
                  data-closeup={key === "closeup" ? active : undefined}
                  data-gate={key === "gate" ? active : undefined}
                  data-yard={key === "yard" ? active : undefined}
                  label={label}
                  aria-label={label}
                  icon={<Icon aria-hidden="true" size={20} />}
                  onClick={reframe(key)}
                >
                  <Text>{label}</Text>
                </Button>
              );
            })}
        </div>
        {!walking && status === "ready" && (
          <div className="tour-overlay">
            <TourTools
              view={view}
              locale={locale}
              campus={campus}
              alternate={alternate}
              currentLabel={selected?.label ?? region?.label ??
                campus.overview.label}
              pinsVisible={pinsVisible}
              onTogglePins={togglePins}
              onVisit={visit}
            />
          </div>
        )}
        {loading && (
          <Stack className="viewer-progress" padding={3}>
            <ProgressBar
              label={phase}
              isIndeterminate={progress?.percent === undefined}
              value={progress?.percent}
              hasValueLabel
            />
          </Stack>
        )}
        {!walking && interactive && (
          <>
            <Stack ref={places} className="viewer-places" gap={0}>
              <Stack
                className="viewer-areas"
                role="group"
                aria-label={t.areas}
                gap={1}
                padding={2}
              >
                {campus.areas.map((area) => {
                  const Icon = areaIcons[area.id] ?? GraduationCap;
                  return (
                    <Button
                      key={area.id}
                      size="lg"
                      variant="ghost"
                      className="viewer-place viewer-area"
                      icon={<Icon aria-hidden="true" size={20} />}
                      label={area.label}
                      data-area={area.id}
                      aria-current={area.id === region?.id}
                      isDisabled={status !== "ready"}
                      onClick={() => enterArea(area.id)}
                    >
                      <Stack gap={1}>
                        <Text>{area.label}</Text>

                        <Text
                          className="viewer-summary"
                          type="supporting"
                          color="secondary"
                        >
                          {area.summary}
                        </Text>
                      </Stack>
                    </Button>
                  );
                })}
              </Stack>
            </Stack>
            <Stack
              className="viewer-description"
              aria-live="polite"
              padding={4}
              gap={2}
              key={view}
            >
              {detail === "failed" && (
                <HStack gap={2} vAlign="center">
                  <Text type="supporting">{t.detailFailed}</Text>
                  <Button
                    className="viewer-retry"
                    size="lg"
                    label={t.retry}
                    onClick={() => {
                      stage.current?.focus();
                      void visit(view);
                    }}
                  />
                </HStack>
              )}
              {region && (
                <Text className="viewer-title">
                  {entrance?.title ?? selected?.label ?? region.label}
                </Text>
              )}
              <Text type="supporting">
                {entrance?.description ??
                  selected?.description ??
                  (region ? t.explore : campus.overview.description)}
                {angle === "closeup" && selected?.pinLabel && " " + t.signage}
              </Text>
            </Stack>
          </>
        )}
        <Stack
          className="viewer-controls"
          hidden={!interactive || walking}
          paddingInline={4}
        >
          <Toolbar
            label={t.tools}
            size="lg"
            gap={0}
            startContent={
              <Text
                id={id("hint")}
                className="viewer-hint"
                type="supporting"
                color="secondary"
              >
                {selected
                  ? `${
                    index + 1
                  } / ${campus.landmarks.length}  ·  ${selected.label}`
                  : (region?.label ?? t.hint)}
              </Text>
            }
            endContent={
              <HStack className="viewer-tools" gap={0}>
                <IconButton
                  variant="ghost"
                  className="viewer-tool viewer-step"
                  label={t.previous}
                  tooltip={t.previous}
                  icon={<CaretLeft aria-hidden="true" size={22} />}
                  isDisabled={status !== "ready"}
                  onClick={() => step(-1)}
                />
                <IconButton
                  variant="ghost"
                  className="viewer-tool viewer-step"
                  label={t.next}
                  tooltip={t.next}
                  icon={<CaretRight aria-hidden="true" size={22} />}
                  isDisabled={status !== "ready"}
                  onClick={() => step(1)}
                />
                {tool(
                  t.zoomIn,
                  <MagnifyingGlassPlus aria-hidden="true" size={22} />,
                  (v) => v.zoom(1.25),
                )}
                {tool(
                  t.zoomOut,
                  <MagnifyingGlassMinus aria-hidden="true" size={22} />,
                  (v) => v.zoom(0.8),
                )}
                {tool(
                  t.left,
                  <ArrowCounterClockwise aria-hidden="true" size={22} />,
                  (v) => v.rotate(-15),
                )}
                {tool(
                  t.right,
                  <ArrowClockwise aria-hidden="true" size={22} />,
                  (v) => v.rotate(15),
                )}
                {tool(
                  t.reset,
                  <CubeFocus aria-hidden="true" size={22} />,
                  (v) => v.reset(),
                )}
              </HStack>
            }
          />
        </Stack>
      </div>
      <Text
        as="p"
        className="viewer-status"
        role="status"
        aria-live="polite"
        data-status={loading ? "loading" : status}
        data-empty={String(!message)}
      >
        {message}
      </Text>
      <footer className="viewer-foot">
        <span>{campus.id === "xingtan" ? t.historicNote : t.note}</span>
        <span id={id("keys")} className="viewer-keys" hidden={walking}>
          {t.keys}
        </span>
      </footer>
    </div>
  );
}
