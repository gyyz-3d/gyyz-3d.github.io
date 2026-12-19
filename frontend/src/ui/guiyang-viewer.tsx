"use client";

import { Button } from "@astryxdesign/core/Button";
import { Dialog, DialogHeader } from "@astryxdesign/core/Dialog";
import { useMediaQuery } from "@astryxdesign/core/hooks";
import { IconButton } from "@astryxdesign/core/IconButton";
import { Layout, LayoutContent, LayoutFooter } from "@astryxdesign/core/Layout";
import { ProgressBar } from "@astryxdesign/core/ProgressBar";
import { HStack, Stack } from "@astryxdesign/core/Stack";
import { Text } from "@astryxdesign/core/Text";
import { Toolbar } from "@astryxdesign/core/Toolbar";
import {
  ArrowClockwise,
  ArrowCounterClockwise,
  CaretLeft,
  CaretRight,
  GraduationCap,
  GlobeHemisphereEast,
  TreeEvergreen,
  Basketball,
  SoccerBall,
  Cube,
  CubeFocus,
  MagnifyingGlassMinus,
  MagnifyingGlassPlus,
  Racquet,
  DoorOpen,
  X,
} from "@phosphor-icons/react/dist/ssr";
import { useEffect, useRef, useState, useSyncExternalStore, type ReactNode } from "react";
import type { guiyangCampus } from "../scenes/guiyang-campus";
import type { CampusViewer, ViewerProgress } from "../scenes/graphics";
import type { Locale } from "../locale";

const areaIcons = {
  study: GraduationCap,
  intl: GlobeHemisphereEast,
  east: SoccerBall,
  life: TreeEvergreen,
  west: Basketball,
};
const angles = ["closeup", "yard", "gate"] as const;
type Angle = (typeof angles)[number];
const angleIcons = { closeup: MagnifyingGlassPlus, yard: Racquet, gate: DoorOpen };
type Status = "idle" | "loading" | "ready" | "unsupported" | "lost" | "failed";

const subscribeNothing = () => () => {};

// Astryx asks for an explicit request to focus anything but the dialog title
// on open; its prop types do not list the private `data-autofocus` marker.
const focusOnOpen = { "data-autofocus": "" } as Record<`data-${string}`, string>;

const copy = {
  en: {
    open: "Explore in 3D",
    title: "3D VIEWER · GUIYANG NO.1 HIGH SCHOOL",
    close: "Close 3D viewer",
    stage: "Interactive 3D model of Guiyang No. 1 High School. Use arrow keys to rotate.",
    hint: "Drag to orbit · Scroll or pinch to zoom",
    keys: "Arrow keys rotate · + / − zoom · Esc closes",
    note: "Prototype illustration · not to scale",
    tools: "3D view controls",
    zoomIn: "Zoom in",
    zoomOut: "Zoom out",
    left: "Rotate left",
    right: "Rotate right",
    reset: "Reset view",
    restore: "Original angle",
    areas: "Campus areas",
    tour: "Nearby landmarks",
    signage: "Grades follow the campus map. Sign placements are illustrative.",
    back: "Area view",
    home: "Back to campus overview",
    explore: "Select a yellow dot to get closer or follow a round arrow to a nearby landmark.",
    previous: "Previous stop",
    next: "Next stop",
    loading: "Preparing the viewer…",
    download: "Downloading model",
    decode: "Reading model…",
    render: "Rendering first frame…",
    detailFailed: "Showing simplified view. Details couldn’t load.",
    retry: "Retry",
    ready: "3D model ready.",
    unsupported: "3D is not supported on this device — showing the poster.",
    lost: "3D view lost — showing the poster.",
    failed: "The 3D model could not be loaded — showing the poster.",
  },
  zh: {
    open: "进入 3D 导览",
    title: "3D 查看器 · 贵阳一中",
    close: "关闭 3D 查看器",
    stage: "贵阳一中交互式 3D 模型。可用方向键旋转。",
    hint: "拖动旋转 · 滚轮或双指缩放",
    keys: "方向键旋转 · + / − 缩放 · Esc 关闭",
    note: "示意图 · 非按比例",
    tools: "3D 视图控制",
    zoomIn: "放大",
    zoomOut: "缩小",
    left: "向左旋转",
    right: "向右旋转",
    reset: "重置视图",
    restore: "还原视角",
    areas: "校园分区",
    tour: "附近景点",
    signage: "年级按校图标注，楼牌位置与样式为示意。",
    back: "返回分区",
    home: "返回校园全景",
    explore: "点黄点近看地标，点圆形箭头前往附近地点。",
    previous: "上一站",
    next: "下一站",
    loading: "正在准备查看器…",
    download: "正在下载模型",
    decode: "正在解析模型…",
    render: "正在绘制首帧…",
    detailFailed: "近景加载失败，仍可浏览简化模型。",
    retry: "重试",
    ready: "3D 模型已就绪。",
    unsupported: "此设备不支持 3D，已显示海报图。",
    lost: "3D 视图已丢失，已显示海报图。",
    failed: "3D 模型加载失败，已显示海报图。",
  },
} as const;

export function GuiyangViewer({
  locale,
  idPrefix,
  campus,
}: {
  locale: Locale;
  idPrefix: string;
  campus: ReturnType<typeof guiyangCampus>;
}) {
  const t = copy[locale === "zh" ? "zh" : "en"];
  // Render the trigger only after hydration so no-JS visitors never see a dead button.
  const mounted = useSyncExternalStore(
    subscribeNothing,
    () => true,
    () => false,
  );
  // Phones get the full-screen sheet; the dialog only opens after hydration.
  const isPhone = useMediaQuery("(max-width: 640px), (max-height: 32rem)");
  const shortViewport = useMediaQuery("(max-height: 32rem)");
  const [status, setStatus] = useState<Status>("idle");
  const [progress, setProgress] = useState<ViewerProgress>();
  const [detail, setDetail] = useState<"idle" | "loading" | "ready" | "failed">("idle");
  const [view, setView] = useState<string>(campus.overview.id);
  const [angle, setAngle] = useState<Angle | null>(null);
  const index = campus.landmarks.findIndex((item) => item.id === view);
  const selected = campus.landmarks[index];
  const entrance = angle === "gate" ? selected?.gate : undefined;
  const backLabel = selected ? t.back : t.home;

  const region = campus.areas.find((a) =>
    selected ? selected.area === a.id : view === "area-" + a.id,
  );
  const [isOpen, setIsOpen] = useState(false);
  const [opened, setOpened] = useState(false);
  const stage = useRef<HTMLDivElement>(null);
  const places = useRef<HTMLDivElement>(null);
  const session = useRef<{ abort: AbortController; request: number; viewer?: CampusViewer }>(null);
  const id = (name: string) => `${idPrefix}guiyang-${name}`;

  const release = () => {
    const current = session.current;
    session.current = null;
    if (!current) return false;
    current.abort.abort();
    void current.viewer?.dispose();
    return true;
  };

  const teardown = () => {
    release();
    setStatus("idle");
    setProgress(undefined);
    setDetail("idle");
    setAngle(null);
    setView(campus.overview.id);
  };

  // Unmounting while open or loading must still abort the fetch and free the renderer.
  useEffect(() => () => void release(), []);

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
      active.scrollIntoView({ block: "nearest", inline: "center", behavior: "instant" });
    };
    reveal();
    const observer = new ResizeObserver(reveal);
    observer.observe(list);
    observer.observe(active);
    return () => observer.disconnect();
  }, [view, status]);

  const start = async () => {
    const host = stage.current;
    if (!host) return;
    const abort = new AbortController();
    const current: NonNullable<typeof session.current> = { abort, request: 0 };
    session.current = current;
    setStatus("loading");
    try {
      // Loaded only now: the Three.js chunk and the model are not fetched before opening.
      const graphics = await import("../scenes/graphics");
      if (abort.signal.aborted) return;
      try {
        current.viewer = await graphics.openCampusViewer(
          host,
          campus.model,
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
            current.request++;
            places.current?.scrollTo(0, 0);
            // Home/0 can remove a focused close-up button from the stage.
            if (host.contains(document.activeElement)) host.focus({ preventScroll: true });
            setView(campus.overview.id);
            setAngle(null);
            setDetail("idle");
            setProgress(undefined);
          },
          [
            ...campus.landmarks.flatMap(({ id, dorms }) =>
              (dorms ?? []).map(([number, x, y, z]) => ({
                anchor: [x, y, z] as const,
                residence: id,
                element: host.querySelector<HTMLElement>(`[data-dorm="${id}-${number}"]`)!,
              })),
            ),
            ...campus.areas.map(({ id, anchor }) => ({
              anchor,
              element: host.querySelector<HTMLButtonElement>(`[data-pin="${id}"]`)!,
            })),
            ...campus.landmarks.map(({ id, anchor, area }) => ({
              anchor,
              area,
              element: host.querySelector<HTMLButtonElement>(`[data-landmark="${id}"]`)!,
            })),
          ],
        );
      } catch (error) {
        if (abort.signal.aborted) return;
        setStatus(error instanceof graphics.GraphicsUnavailable ? "unsupported" : "failed");
        return;
      }
      if (session.current !== current) {
        void current.viewer.dispose();
        return;
      }
      setStatus("ready");
    } catch {
      if (session.current === current) setStatus("failed");
    }
  };

  const reframe = (key: Angle) => () => {
    const pose = selected?.[key];
    if (!pose || detail !== "ready") return;
    session.current?.viewer?.reframe(angle === key ? selected : pose);
    setAngle(angle === key ? null : key);
  };

  const visit = async (name: string) => {
    const current = session.current;
    if (!current?.viewer) return;
    const destination = campus.landmarks.find((item) => item.id === name);
    if (!destination) return current.viewer.reset();

    // Same-zone selections may share a fetch but only the latest owns the UI.
    const request = ++current.request;
    const active = () => current === session.current && current.request === request;
    setView(name);
    setAngle(null);
    setDetail("loading");
    if (detail !== "loading" || selected?.zone !== destination.zone) setProgress(undefined);
    try {
      await current.viewer.focus(destination, (update) => {
        if (active()) setProgress(update);
      });
      if (active()) setDetail("ready");
    } catch {
      if (active()) setDetail("failed");
    }
  };

  const enterArea = (area: string) => {
    const current = session.current;
    const destination = campus.areas.find((item) => item.id === area);
    if (!current?.viewer || !destination) return;
    current.request++;
    current.viewer.survey(area, destination.pose);
    setView("area-" + area);
    setDetail("idle");
    setAngle(null);
    setProgress(undefined);
  };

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

  const show = () => {
    if (isOpen) return;
    setOpened(true);
    setIsOpen(true);
    teardown();
    // The stage is already in the (closed) dialog; the renderer sizes itself
    // with a ResizeObserver once the dialog is shown.
    void start();
  };

  const hide = () => {
    setIsOpen(false);
    teardown();
  };

  const tool = (label: string, icon: ReactNode, act: (viewer: CampusViewer) => void) => (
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
    <>
      {mounted ? (
        <Button
          variant="primary"
          size="lg"
          label={t.open}
          icon={<Cube aria-hidden="true" size={18} />}
          aria-haspopup="dialog"
          className="viewer-trigger"
          onClick={show}
        />
      ) : null}
      <Dialog
        isOpen={isOpen}
        onOpenChange={(open) => {
          if (!open) hide();
        }}
        variant={isPhone ? "fullscreen" : "standard"}
        width="80rem"
        maxHeight="min(54rem, 94dvh)"
        className="viewer-dialog"
      >
        <Layout
          header={
            <DialogHeader
              title={t.title}
              endContent={
                <IconButton
                  variant="ghost"
                  size="lg"
                  className="viewer-close"
                  label={t.close}
                  icon={<X aria-hidden="true" size={20} />}
                  onClick={hide}
                  {...focusOnOpen}
                />
              }
            />
          }
          content={
            <LayoutContent className="viewer-content">
              <div
                className="viewer-body"
                data-status={status}
                data-view={view}
                data-detail-status={detail}
              >
                <div
                  ref={stage}
                  className="viewer-stage"
                  tabIndex={0}
                  role="group"
                  aria-label={t.stage}
                  aria-describedby={`${id("hint")} ${id("keys")}`}
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    className="viewer-poster"
                    src={opened ? campus.poster : undefined}
                    alt={campus.alt}
                    decoding="async"
                  />
                  <Stack
                    className="viewer-pins"
                    gap={0}
                    role="group"
                    aria-label={region ? t.tour : t.areas}
                  >
                    {campus.landmarks.flatMap(({ id, dorms }) =>
                      (dorms ?? []).map(([number]) => (
                        <Text
                          key={id + number}
                          data-dorm={id + "-" + number}
                          className="viewer-dorm"
                          aria-hidden="true"
                        >
                          {number}
                        </Text>
                      )),
                    )}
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
                        onClick={() => {
                          stage.current?.focus({ preventScroll: true });
                          void visit(item.id);
                        }}
                      />
                    ))}
                  </Stack>
                  {region && (
                    <Button
                      variant="secondary"
                      size="lg"
                      className="viewer-back"
                      data-back={selected ? "area" : "overview"}
                      label={backLabel}
                      aria-label={backLabel}
                      icon={<CaretLeft aria-hidden="true" size={18} />}
                      onClick={() => {
                        stage.current?.focus({ preventScroll: true });
                        if (selected) enterArea(selected.area);
                        else session.current?.viewer?.reset();
                      }}
                    >
                      <Text>{backLabel}</Text>
                    </Button>
                  )}
                  {detail === "ready" &&
                    selected &&
                    angles.map((key) => {
                      const pose = selected[key];
                      if (!pose) return null;
                      const active = angle === key;
                      const label = active ? t.restore : pose.label;
                      const Icon = active ? MagnifyingGlassMinus : angleIcons[key];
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
                {interactive && (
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
                          const Icon = areaIcons[area.id];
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
                        {angle === "closeup" &&
                          (selected?.pinLabel || selected?.id === "admin") &&
                          " " + t.signage}
                      </Text>
                    </Stack>
                  </>
                )}
                <Stack className="viewer-controls" hidden={!interactive} paddingInline={4}>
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
                          ? `${index + 1} / ${campus.landmarks.length}  ·  ${selected.label}`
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
                        {tool(t.zoomIn, <MagnifyingGlassPlus aria-hidden="true" size={22} />, (v) =>
                          v.zoom(1.25),
                        )}
                        {tool(
                          t.zoomOut,
                          <MagnifyingGlassMinus aria-hidden="true" size={22} />,
                          (v) => v.zoom(0.8),
                        )}
                        {tool(t.left, <ArrowCounterClockwise aria-hidden="true" size={22} />, (v) =>
                          v.rotate(-15),
                        )}
                        {tool(t.right, <ArrowClockwise aria-hidden="true" size={22} />, (v) =>
                          v.rotate(15),
                        )}
                        {tool(t.reset, <CubeFocus aria-hidden="true" size={22} />, (v) =>
                          v.reset(),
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
            </LayoutContent>
          }
          footer={
            <LayoutFooter
              hasDivider
              className="viewer-foot"
              padding={shortViewport ? 1 : undefined}
            >
              <HStack gap={2} hAlign="between" wrap="wrap">
                <Text type="supporting" color="secondary">
                  {t.note}
                </Text>
                <Text id={id("keys")} className="viewer-keys" type="supporting" color="secondary">
                  {t.keys}
                </Text>
              </HStack>
            </LayoutFooter>
          }
        />
      </Dialog>
    </>
  );
}
