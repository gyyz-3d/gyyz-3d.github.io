import {
  DoubleSide,
  Group,
  Mesh,
  MeshLambertMaterial,
  MeshPhongMaterial,
} from "three/webgpu";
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
    // Only metal has moving highlights. Masonry and foliage still
    // share the same diffuse material, with no extra image requests.
    let paint: MeshLambertMaterial | undefined;
    let brass: MeshPhongMaterial | undefined;
    let bronze: MeshPhongMaterial | undefined;
    decoded.scene.traverse((object) => {
      if (object instanceof Mesh) {
        if (object.name.startsWith("brass_")) {
          brass ??= new MeshPhongMaterial({
            vertexColors: true,
            flatShading: true,
            side: DoubleSide,
            specular: 0xffdc90,
            shininess: 18,
          });
          object.material = brass;
        } else if (object.name.startsWith("bronze_")) {
          bronze ??= new MeshPhongMaterial({
            vertexColors: true,
            flatShading: true,
            side: DoubleSide,
            specular: 0x815132,
            shininess: 8,
          });
          object.material = bronze;
        } else {
          paint ??= new MeshLambertMaterial({
            vertexColors: true,
            flatShading: true,
            side: DoubleSide,
          });
          object.material = paint;
        }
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
