const caps = { low: 0.75, medium: 1, high: 1.5, ultra: 2 };
export type WalkQuality = "auto" | keyof typeof caps;

// Keep this controller for a viewer's lifetime. Only sample consecutive
// walking frames, since the rest of the viewer renders on demand.
export function walkQuality(mobile: boolean, warn: () => void) {
  const budget = 1000 / (mobile ? 30 : 60);
  let mode: WalkQuality = "auto";
  let cap = caps.ultra;
  let warned = false;
  let frames = 0;
  let elapsed = 0;
  let slow = 0;
  let smooth = 0;

  function pause() {
    frames =
      elapsed =
      slow =
      smooth =
        0;
  }

  return {
    pause,
    ratio: () => cap,
    select(next: WalkQuality) {
      if (next === mode) return;
      pause();
      mode = next;
      cap = next === "auto" ? caps.ultra : caps[next];
    },
    sample(dtMS: number) {
      if (!Number.isFinite(dtMS) || dtMS <= 0) return;
      frames++;
      elapsed += Math.min(dtMS, 250);
      if (elapsed < 500) return;

      // Judge half-second windows with a dead band near the target. Wait
      // longer to raise resolution than to reduce it after a sustained drop.
      const average = elapsed / frames;
      frames = elapsed = 0;
      slow = average > budget * 1.1 ? slow + 1 : 0;
      smooth = average <= budget * 1.02 ? smooth + 1 : 0;
      if (mode !== "auto") {
        if (slow >= 6 && !warned) {
          warned = true;
          warn();
        }
      } else if (slow >= 3) {
        cap = Math.max(caps.low, cap - 0.25);
        slow = 0;
      } else if (smooth >= 12) {
        cap = Math.min(caps.ultra, cap + 0.25);
        smooth = 0;
      }
    },
  };
}
