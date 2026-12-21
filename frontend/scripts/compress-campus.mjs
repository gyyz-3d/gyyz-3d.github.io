// Pack the single-buffer GLBs emitted by 3d-render/mesh.py before publication.
import { MeshoptEncoder } from "meshoptimizer/encoder";
import { readFile, writeFile } from "node:fs/promises";
import { basename } from "node:path";

const extension = "EXT_meshopt_compression";

async function compress(path) {
  const source = await readFile(path);
  const jsonEnd = 20 + source.readUInt32LE(12);
  const model = JSON.parse(source.toString("utf8", 20, jsonEnd));
  if (
    model.buffers.length !== 1 ||
    model.buffers[0].uri ||
    model.extensionsUsed.includes(extension)
  ) {
    throw new Error(`Expected an uncompressed, embedded campus model: ${path}`);
  }
  const bin = source.subarray(jsonEnd + 8);
  const chunks = [];
  let offset = 0;

  // Buffer 1 reserves the decoded address space only. The single BIN chunk
  // contains the compressed geometry and the original camera tracks.
  model.extensionsUsed.push(extension);
  model.extensionsRequired.push(extension);
  model.buffers.push({
    byteLength: bin.length,
    extensions: { [extension]: { fallback: true } },
  });
  for (const view of model.bufferViews) {
    let bytes = bin.subarray(
      view.byteOffset,
      view.byteOffset + view.byteLength,
    );
    if (view.target) {
      // Each geometry view stores padded vertex data or 16-bit triangle indices.
      const mode = view.target === 34963 ? "TRIANGLES" : "ATTRIBUTES";
      const byteStride = view.byteStride ?? 2;
      const count = view.byteLength / byteStride;
      bytes = MeshoptEncoder.encodeGltfBuffer(
        bytes,
        count,
        byteStride,
        mode,
        0,
      );
      view.buffer = 1;
      view.extensions = {
        [extension]: {
          buffer: 0,
          byteOffset: offset,
          byteLength: bytes.length,
          byteStride,
          count,
          mode,
        },
      };
    } else {
      view.byteOffset = offset;
    }
    const padding = Buffer.alloc(-bytes.length & 3);
    chunks.push(bytes, padding);
    offset += bytes.length + padding.length;
  }
  model.buffers[0].byteLength = offset;
  const json = Buffer.from(JSON.stringify(model));
  const spaces = Buffer.alloc(-json.length & 3, 0x20);
  const header = source.subarray(0, 20);
  const binHeader = source.subarray(jsonEnd, jsonEnd + 8);
  header.writeUInt32LE(28 + json.length + spaces.length + offset, 8);
  header.writeUInt32LE(json.length + spaces.length, 12);
  binHeader.writeUInt32LE(offset);
  const result = Buffer.concat([header, json, spaces, binHeader, ...chunks]);
  await writeFile(path, result);
  console.log(`${basename(path)}: ${result.length} bytes compressed`);
}

await MeshoptEncoder.ready;
for (const path of process.argv.slice(2)) await compress(path);
