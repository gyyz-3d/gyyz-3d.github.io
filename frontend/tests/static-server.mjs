import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, resolve, sep } from "node:path";

const output = resolve("out");
const mime = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css",
  ".js": "text/javascript",
  ".xml": "application/xml",
  ".txt": "text/plain",
  ".jpg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
  ".glb": "model/gltf-binary",
  ".svg": "image/svg+xml",
};

export async function serve(mount = "", gameFile, gameResponse) {
  const missing = await readFile(resolve(output, "404.html"));
  const server = createServer(async (req, res) => {
    try {
      const path = new URL(req.url, "http://localhost").pathname;
      const rooted = path.startsWith(`${mount}/`);
      const relative = rooted
        ? decodeURIComponent(path.slice(mount.length))
        : "";
      if (gameFile && relative === "/game/game-support.json") {
        res.writeHead(200, { "Content-Type": "application/json" });
        return res.end(
          await readFile(resolve(gameFile, "..", "game-support.json")),
        );
      }
      if (gameFile && relative === "/game/") {
        const game = await readFile(gameFile);
        res.writeHead(200, {
          "Content-Type": mime[".html"],
          "Content-Length": game.byteLength,
        });
        if (gameResponse) return gameResponse(res, game);
        return res.end(game);
      }
      const filename = resolve(
        output,
        `.${relative}${relative.endsWith("/") ? "index.html" : ""}`,
      );
      if (rooted && filename.startsWith(`${output}${sep}`)) {
        const data = await readFile(filename).catch((error) => {
          if (!["ENOENT", "ENOTDIR", "EISDIR"].includes(error.code)) {
            throw error;
          }
        });
        if (data) {
          res.writeHead(200, {
            "Content-Type": mime[extname(filename)] ??
              "application/octet-stream",
            "Content-Length": data.byteLength,
          });
          return res.end(data);
        }
        if (!relative.endsWith("/") && !extname(relative)) {
          const exists = await readFile(resolve(filename, "index.html")).then(
            () => true,
            () => false,
          );
          if (exists) {
            res.writeHead(308, { Location: `${path}/` });
            return res.end();
          }
        }
      }
      res.writeHead(404, { "Content-Type": mime[".html"] });
      res.end(missing);
    } catch (error) {
      res.writeHead(500);
      res.end(String(error));
    }
  });
  await new Promise((done, reject) =>
    server.once("error", reject).listen(0, "127.0.0.1", done)
  );
  return { server, base: `http://127.0.0.1:${server.address().port}${mount}` };
}
