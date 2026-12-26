import {
  CaretLeft,
  MouseSimple,
  SlidersHorizontal,
} from "@phosphor-icons/react/dist/ssr";
import type { Locale } from "../locale";
import type { WalkQuality } from "../scenes/walk-quality";
import type { WalkHint } from "../scenes/plaza-walk";
import { plazaMap, plazaStart } from "../scenes/plaza-ground";
import "./plaza-controls.css";

const labels = {
  zh: {
    back: "返回鸟瞰",
    square: "中心广场",
    building: "逸群楼",
    quality: "画质",
    options: {
      auto: "自适应",
      low: "流畅",
      medium: "均衡",
      high: "高清",
      ultra: "极致",
    },
    lock: "沉浸模式",
    unlock: "退出沉浸",
    escape: "移动鼠标转头 · Esc 释放鼠标",
    keys: "WASD 行走 · 拖动看景 · 点击地面前往",
    touch: "摇杆或点地行走 · 滑动看景",
    boundary: "步行试点限中心广场平地，请选择广场内的铺地。",
    lockFailed: "暂时无法锁定鼠标，仍可拖动看景。",
    slow: "当前画质下步行较卡，建议切换到自适应。",
  },
  en: {
    back: "Aerial view",
    square: "Central Square",
    building: "Yiqun Building",
    quality: "Quality",
    options: {
      auto: "Auto",
      low: "Low",
      medium: "Medium",
      high: "High",
      ultra: "Ultra",
    },
    lock: "Immersive",
    unlock: "Exit immersive",
    escape: "Mouse to look · Esc to release",
    keys: "WASD to walk · Drag to look · Click the paving to move",
    touch: "Use the stick or tap to walk · Swipe to look",
    boundary: "Choose level paving inside Central Square.",
    lockFailed: "Mouse lock unavailable. Drag to look around.",
    slow: "Walking is running slowly. Try Auto quality.",
  },
};

export function WalkNotice(
  { locale, reason }: { locale: Locale; reason: WalkHint },
) {
  return (
    <div role="status" className="walk-notice">{labels[locale][reason]}</div>
  );
}

export function PlazaControls(
  { locale, locked, quality, onQuality, onLock, onExit }: {
    locale: Locale;
    locked: boolean;
    quality: WalkQuality;
    onQuality: (q: WalkQuality) => void;
    onLock: () => void;
    onExit: () => void;
  },
) {
  const t = labels[locale];
  const center = plazaMap(plazaStart);
  return (
    <>
      <div className="walk-bar">
        <button type="button" data-walk-exit="" onClick={onExit}>
          <CaretLeft size={18} aria-hidden="true" />
          {t.back}
        </button>
        <div className="walk-options">
          <button
            type="button"
            data-walk-lock=""
            aria-pressed={locked}
            aria-label={locked ? t.unlock : t.lock}
            onClick={onLock}
            title={locked ? t.unlock : t.lock}
          >
            <MouseSimple size={19} aria-hidden="true" />
            <span>{locked ? t.unlock : t.lock}</span>
          </button>
          <label>
            <SlidersHorizontal size={18} aria-hidden="true" />
            <select
              data-walk-quality=""
              value={quality}
              aria-label={t.quality}
              onChange={(e) => onQuality(e.currentTarget.value as WalkQuality)}
            >
              {Object.entries(t.options).map(([id, name]) => (
                <option key={id} value={id}>{name}</option>
              ))}
            </select>
          </label>
        </div>
      </div>
      <div data-walk-stick="" aria-hidden="true">
        <div />
      </div>
      <div className="walk-map" aria-hidden="true">
        <div>{t.building}</div>
        <div className="walk-map-ground">
          <i style={{ top: center.v * 100 + "%" }} />
          <span data-walk-position="" />
        </div>
        <strong>{t.square}</strong>
      </div>
      <div className="walk-instruction">
        <span>{locked ? t.escape : t.keys}</span>
        <span>{t.touch}</span>
      </div>
    </>
  );
}
