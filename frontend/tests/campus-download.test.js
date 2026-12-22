import { expect } from "@std/expect";
import { downloadModel } from "../src/scenes/campus-download";

const stream = (headers) => {
  const body = new ReadableStream({
    start(controller) {
      controller.enqueue(new Uint8Array([1, 2]));
      controller.enqueue(new Uint8Array([3, 4]));
      controller.close();
    },
  });
  return Promise.resolve(new Response(body, { headers }));
};

Deno.test("the early response is read once with progress against the wire length", async () => {
  const updates = [];
  const bytes = await downloadModel(
    stream({ "Content-Length": "4" }),
    new AbortController().signal,
    (p) => updates.push(p.percent),
  );
  expect([...new Uint8Array(bytes)]).toEqual([1, 2, 3, 4]);
  expect(updates.at(-1)).toBe(100);
  expect(updates[0]).toBeUndefined();
});

Deno.test("encoded responses do not compare decoded bytes to a compressed length", async () => {
  const updates = [];
  const bytes = await downloadModel(
    stream({ "Content-Length": "2", "Content-Encoding": "gzip" }),
    new AbortController().signal,
    (p) => updates.push(p),
  );
  expect(bytes.byteLength).toBe(4);
  expect(updates).toEqual([{ phase: "download" }]);
});

Deno.test("a truncated or cancelled response cannot reach the decoder", async () => {
  const abort = new AbortController();
  const source = stream({ "Content-Length": "8" });
  await expect(downloadModel(source, abort.signal, () => {})).rejects.toThrow(
    "Incomplete",
  );
  abort.abort();
  await expect(
    downloadModel(stream({}), abort.signal, () => {}),
  ).rejects.toHaveProperty("name", "AbortError");
});
