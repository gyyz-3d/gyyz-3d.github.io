export type ViewerProgress = {
  phase: "download" | "decode" | "render";
  percent?: number;
};
type Report = (progress: ViewerProgress) => void;

export async function downloadModel(
  source: string | Promise<Response>,
  signal: AbortSignal,
  report: Report,
) {
  report({ phase: "download" });
  // The exported GLBs have stable filenames. Revalidate before reusing a
  // cached version so an older campus layout cannot mix with new detail files.
  const response =
    typeof source === "string"
      ? await fetch(source, { signal, cache: "no-cache" })
      : await source;
  signal.throwIfAborted();
  if (!response.ok) throw new Error(`Campus model HTTP ${response.status}`);
  const length = response.headers.get("content-length") ?? "";
  const encoding = response.headers.get("content-encoding");
  const total = Number(length);
  // Compressed or lengthless responses have no comparable byte denominator.
  if (
    !response.body ||
    (encoding && encoding.toLowerCase() !== "identity") ||
    !/^\d+$/.test(length) ||
    !Number.isSafeInteger(total) ||
    total <= 0 ||
    total > 2 * 1024 * 1024
  ) {
    return response.arrayBuffer();
  }
  const reader = response.body.getReader();
  const bytes = new Uint8Array(total);
  let received = 0;
  let last = 0;
  try {
    while (true) {
      const { done, value } = await reader.read();
      signal.throwIfAborted();
      if (done) break;
      bytes.set(value, received);
      received += value.byteLength;
      const percent = Math.floor((received / total) * 100);
      if (percent !== last) {
        report({ phase: "download", percent });
        last = percent;
      }
    }
  } finally {
    reader.releaseLock();
  }
  if (received !== total) throw new Error("Incomplete campus model");
  return bytes.buffer;
}
