import { guides } from "../content/guides";
import { guidePath, shareUrl } from "../site-urls";
import { track } from "../analytics";
import {
  BookOpen as GuideIcon,
  Check,
  Eye,
  EyeSlash,
  LinkSimple,
  MagnifyingGlass,
  ShareNetwork,
  X,
} from "@phosphor-icons/react/dist/ssr";
import { useEffect, useId, useMemo, useRef, useState } from "react";
import type { Locale } from "../locale";
import { buildSearchIndex, searchCampus } from "../scenes/campus-search";
import type { Campus } from "../scenes/guiyang-campus";
import "./tour-tools.css";

export type AlternateLabels = Parameters<typeof buildSearchIndex>[1];

type SearchProps = {
  locale: Locale;
  campus: Campus;
  alternate: AlternateLabels;
  onVisit: (id: string) => void;
};

type Props = SearchProps & {
  view: string;
  currentLabel: string;
  pinsVisible: boolean;
  onTogglePins: () => void;
};

const copy = {
  zh: {
    showPins: "显示地图标记",
    hidePins: "隐藏地图标记",
    search: "搜索全校",
    placeholder: "名称、拼音或首字母",
    results: "搜索结果",
    none: "未找到地点，试试其他名称或拼音。",
    close: "收起搜索",
    clear: "清空搜索",
    copy: "复制链接",
    copied: "链接已复制",
    share: "分享当前视角",
    shared: "已打开系统分享",
    manual: "请手动复制链接",
  },
  en: {
    showPins: "Show map markers",
    hidePins: "Hide map markers",
    search: "Search campus",
    placeholder: "Name, pinyin or initials",
    results: "Search results",
    none: "No matches. Try another name or spelling.",
    close: "Close search",
    clear: "Clear search",
    copy: "Copy link",
    copied: "Link copied",
    share: "Share current view",
    shared: "Share sheet opened",
    manual: "Copy this link manually",
  },
};

export function TourTools({
  view,
  locale,
  campus,
  alternate,
  onVisit,
  currentLabel,
  pinsVisible,
  onTogglePins,
}: Props) {
  const t = copy[locale];
  const guide = guides.find((g) => g.stops.includes(view));
  const PinIcon = pinsVisible ? Eye : EyeSlash;
  const root = useRef<HTMLDivElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);
  const panel = useId();
  const [open, setOpen] = useState(false);
  const [feedback, setFeedback] = useState("");
  const [manual, setManual] = useState("");
  const visible = open || !!manual;

  function dismiss() {
    setOpen(false);
    setManual("");
    setFeedback("");
  }

  useEffect(() => {
    if (!visible) return;
    function outside(event: Event) {
      if (!root.current?.contains(event.target as Node)) dismiss();
    }
    document.addEventListener("pointerdown", outside);
    document.addEventListener("focusin", outside);
    window.addEventListener("hashchange", dismiss);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("focusin", outside);
      window.removeEventListener("hashchange", dismiss);
    };
  }, [visible]);

  useEffect(() => {
    if (!feedback) return;
    const timeout = window.setTimeout(() => setFeedback(""), 2000);
    return () => window.clearTimeout(timeout);
  }, [feedback]);

  async function share(native: boolean) {
    dismiss();
    track("share_action");
    const url = shareUrl(window.location.href);
    if (native) {
      try {
        await navigator.share({
          title: currentLabel + " · " + campus.school,
          url,
        });
        setFeedback(t.shared);
        return;
      } catch (error) {
        if (error instanceof Error && error.name === "AbortError") {
          track("share_cancel");
          return;
        }
        setManual(url);
        return;
      }
    }
    try {
      await navigator.clipboard.writeText(url);
      track("share_copy");
      setFeedback(t.copied);
    } catch {
      setManual(url);
    }
  }

  return (
    <div
      className="tour-tools"
      ref={root}
      onKeyDown={(event) => {
        if (
          event.key === "Escape" &&
          visible &&
          !event.nativeEvent.isComposing
        ) {
          event.preventDefault();
          dismiss();
          toggle.current?.focus();
        }
      }}
    >
      <button
        type="button"
        aria-label={t.showPins}
        aria-pressed={pinsVisible}
        title={pinsVisible ? t.hidePins : t.showPins}
        onClick={() => {
          dismiss();
          onTogglePins();
        }}
      >
        <PinIcon size={20} aria-hidden />
      </button>
      <button
        type="button"
        data-tour-search=""
        ref={toggle}
        aria-label={open ? t.close : t.search}
        aria-expanded={open}
        aria-controls={open ? panel : undefined}
        title={open ? t.close : t.search}
        onClick={() => {
          dismiss();
          setOpen(!open);
        }}
      >
        {open ? <X size={20} /> : <MagnifyingGlass size={20} />}
        <span>{t.search}</span>
      </button>
      <button
        type="button"
        data-tour-copy=""
        aria-label={t.copy}
        title={t.copy + " · " + currentLabel}
        onClick={() => void share(false)}
      >
        {feedback === t.copied ? <Check size={20} /> : <LinkSimple size={20} />}
      </button>
      {typeof navigator !== "undefined" &&
        typeof navigator.share === "function" && (
          <button
            type="button"
            data-tour-share=""
            aria-label={t.share}
            title={t.share + " · " + currentLabel}
            onClick={() => void share(true)}
          >
            <ShareNetwork size={20} />
          </button>
        )}
      {guide && (
        <a
          className="guide-link"
          title={guide[locale].title}
          aria-label={
            (locale === "zh" ? "分享专题 · " : "Share guide · ") +
            guide[locale].title
          }
          href={guidePath(locale, guide.slug) + "#share"}
        >
          <GuideIcon size={20} aria-hidden />
        </a>
      )}
      <span role="status" className="tour-feedback">
        {feedback}
      </span>
      {manual && (
        <label className="tour-panel">
          {t.manual}
          <input
            autoFocus
            readOnly
            value={manual}
            onFocus={(event) => event.target.select()}
          />
        </label>
      )}
      {open && (
        <CampusSearch
          panel={panel}
          locale={locale}
          campus={campus}
          alternate={alternate}
          onVisit={(id) => {
            dismiss();
            toggle.current?.focus({ preventScroll: true });
            onVisit(id);
          }}
        />
      )}
    </div>
  );
}

function CampusSearch({
  locale,
  campus,
  alternate,
  panel,
  onVisit,
}: SearchProps & { panel: string }) {
  const t = copy[locale];
  const index = useMemo(
    () => buildSearchIndex(campus.landmarks, alternate),
    [campus, alternate],
  );
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(-1);
  const results = searchCampus(index, query);
  const selected = results[active];
  const listId = panel + "-results";
  const input = useRef<HTMLInputElement>(null);
  const highlighted = useRef<HTMLLIElement>(null);
  useEffect(() => {
    highlighted.current?.scrollIntoView({ block: "nearest" });
  }, [active, query]);

  return (
    <div className="tour-panel" id={panel} role="search" aria-label={t.search}>
      <div className="tour-query">
        <input
          ref={input}
          autoFocus
          role="combobox"
          aria-label={t.search}
          aria-autocomplete="list"
          aria-controls={listId}
          aria-expanded
          aria-activedescendant={selected ? listId + selected.id : undefined}
          autoComplete="off"
          spellCheck={false}
          enterKeyHint="go"
          placeholder={t.placeholder}
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            setActive(event.target.value.trim() ? 0 : -1);
          }}
          onKeyDown={(event) => {
            if (
              event.nativeEvent.isComposing ||
              event.keyCode === 229 ||
              !results.length
            )
              return;
            if (event.key === "ArrowDown" || event.key === "ArrowUp") {
              event.preventDefault();
              const step = event.key === "ArrowDown" ? 1 : -1;
              const from = active === -1 && step === -1 ? 0 : active;
              setActive((from + step + results.length) % results.length);
            } else if (event.key === "Enter" && selected) {
              event.preventDefault();
              onVisit(selected.id);
            }
          }}
        />
        {query && (
          <button
            type="button"
            aria-label={t.clear}
            onClick={() => {
              setQuery("");
              setActive(-1);
              input.current?.focus();
            }}
          >
            <X size={18} />
          </button>
        )}
      </div>
      <ul role="listbox" id={listId} aria-label={t.results}>
        {results.map(({ id, label, area, parent }, i) => (
          <li
            key={id}
            role="option"
            data-result={id}
            id={listId + id}
            ref={active === i ? highlighted : undefined}
            aria-selected={active === i}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => onVisit(id)}
          >
            <span>
              {label}
              {parent && <small>{parent}</small>}
            </span>
            <small>
              {campus.areas.find((item) => item.id === area)?.label}
            </small>
          </li>
        ))}
      </ul>
      {!results.length && <span role="status">{t.none}</span>}
    </div>
  );
}
