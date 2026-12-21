import { DoubleSide, Group, Mesh, MeshLambertMaterial } from "three/webgpu";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { downloadModel, type ViewerProgress } from "./campus-download";

export type { ViewerProgress };

export function releaseModel(model: Group) {
  const resources = new Set<{ dispose(): void }>();
  model.traverse((object) => {
    if (!(object instanceof Mesh)) return;
    resources.add(object.geometry);
    resources.add(object.material);
  });
  model.removeFromParent();
  for (const resource of resources) resource.dispose();
}

export async function loadModel(
  source: string | Promise<Response>,
  signal: AbortSignal,
  report: (progress: ViewerProgress) => void,
) {
  const bytes = await downloadModel(source, signal, report);
  signal.throwIfAborted();
  report({ phase: "decode" });
  const decoded = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(bytes, "");
  try {
    signal.throwIfAborted();
    // Reflections and colour gradients are painted into the vertices. All
    // primitives in a file share one diffuse shader and have no textures.
    let paint: MeshLambertMaterial | undefined;
    decoded.scene.traverse((object) => {
      if (object instanceof Mesh) {
        paint ??= new MeshLambertMaterial({
          vertexColors: true,
          flatShading: true,
          side: DoubleSide,
        });
        object.material = paint;
        // Let the buildings occlude the large terrain triangles before shading them.
        if (object.name === "base") object.renderOrder = 1;
        object.castShadow = true;
        object.receiveShadow = true;
      }
    });
    if (!paint) throw new Error("Empty campus model");
    report({ phase: "render" });
    return decoded;
  } catch (error) {
    // Parsing itself is not abortable. Release a late result even after cancellation.
    releaseModel(decoded.scene);
    throw error;
  }
}
