import { Group, Mesh, Texture } from "three/webgpu";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

export type ViewerProgress = { phase: "download" | "decode" | "render"; percent?: number };
type Report = (progress: ViewerProgress) => void;

export function releaseModel(model: Group) {
  const resources = new Set<{ dispose(): void }>();
  model.traverse((object) => {
    if (!(object instanceof Mesh)) return;
    resources.add(object.geometry);
    for (const m of Array.isArray(object.material) ? object.material : [object.material]) {
      resources.add(m);
      for (const value of Object.values(m)) if (value instanceof Texture) resources.add(value);
    }
  });
  model.removeFromParent();
  for (const resource of resources) resource.dispose();
}

async function download(url: string, signal: AbortSignal, report: Report) {
  report({ phase: "download" });
  // The exported GLBs have stable filenames. Revalidate before reusing a
  // cached version so an older campus layout cannot mix with new detail files.
  const response = await fetch(url, { signal, cache: "no-cache" });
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
    total <= 0
  ) {
    return response.arrayBuffer();
  }
  const reader = response.body.getReader();
  const chunks: Uint8Array[] = [];
  let received = 0;
  let last: number | undefined;
  try {
    while (true) {
      const { done, value } = await reader.read();
      signal.throwIfAborted();
      if (done) break;
      chunks.push(value);
      received += value.byteLength;
      const percent = received <= total ? Math.floor((received / total) * 100) : undefined;
      if (percent !== last) {
        report({ phase: "download", percent });
        last = percent;
      }
    }
  } finally {
    reader.releaseLock();
  }
  const bytes = new Uint8Array(received);
  let start = 0;
  for (const chunk of chunks) {
    bytes.set(chunk, start);
    start += chunk.byteLength;
  }
  return bytes.buffer;
}

// Let the UI paint between costly stages. A hidden tab resumes on its next frame.
function nextFrame(signal: AbortSignal) {
  signal.throwIfAborted();
  return new Promise<void>((resolve, reject) => {
    const frame = requestAnimationFrame(() => {
      signal.removeEventListener("abort", cancel);
      resolve();
    });
    function cancel() {
      cancelAnimationFrame(frame);
      reject(signal.reason);
    }
    signal.addEventListener("abort", cancel, { once: true });
  });
}

export async function loadModel(url: string, signal: AbortSignal, report: Report) {
  const bytes = await download(url, signal, report);
  signal.throwIfAborted();
  report({ phase: "decode" });
  await nextFrame(signal);
  const decoded = await new GLTFLoader().parseAsync(bytes, "");
  try {
    signal.throwIfAborted();
    let meshes = 0;
    decoded.scene.traverse((object) => {
      if (object instanceof Mesh) {
        meshes++;
        object.castShadow = true;
        object.receiveShadow = true;
      }
    });
    if (!meshes) throw new Error("Empty campus model");
    report({ phase: "render" });
    await nextFrame(signal);
    return decoded;
  } catch (error) {
    // Parsing itself is not abortable. Release a late result even after cancellation.
    releaseModel(decoded.scene);
    throw error;
  }
}
