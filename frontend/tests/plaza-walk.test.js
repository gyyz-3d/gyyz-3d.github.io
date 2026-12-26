import { expect } from "@std/expect";
import {
  BoxGeometry,
  Group,
  Mesh,
  OrthographicCamera,
  PerspectiveCamera,
  Vector2,
  Vector3,
} from "three/webgpu";
import { eyeHeight, plazaFloor, plazaStart } from "../src/scenes/plaza-ground";
import { pickPlaza } from "../src/scenes/plaza-walk";

const { x, z } = plazaStart;

Deno.test("overhead and fixed views land only on unobstructed plaza paving", () => {
  const scene = new Group();
  // A raised paving inset and a removable obstruction above it.
  const inset = new Mesh(new BoxGeometry(10, 0.08, 10));
  inset.position.set(x, plazaFloor + 0.04, z);
  const wall = new Mesh(new BoxGeometry(2, 3, 2));
  wall.position.set(x, plazaFloor + 1.5, z);
  scene.add(inset, wall);
  scene.updateMatrixWorld();

  for (
    const camera of [
      new OrthographicCamera(-20, 20, 15, -15),
      new PerspectiveCamera(60, 4 / 3),
    ]
  ) {
    camera.position.set(x + 4, 16, z + 8);
    camera.lookAt(x + 2, plazaFloor, z);
    camera.updateMatrixWorld();
    const screen = new Vector3(x, plazaFloor, z).project(camera);
    const tap = new Vector2(screen.x, screen.y);
    wall.visible = true;
    expect(pickPlaza(camera, tap, scene)).toBeUndefined();
    wall.visible = false;
    const landing = pickPlaza(camera, tap, scene);
    expect(landing.x).toBeCloseTo(x, 6);
    expect(landing.z).toBeCloseTo(z, 6);
    expect(pickPlaza(camera, tap, new Group())).toBeUndefined();
  }
});

Deno.test("walking taps reject sky, horizon and ground beyond the trial", () => {
  const camera = new PerspectiveCamera(60);
  camera.position.set(x, plazaFloor + eyeHeight, z);
  camera.updateMatrixWorld();
  const pick = (y) => pickPlaza(camera, new Vector2(0, y));
  expect(pick(0.5)).toBeUndefined();
  expect(pick(0)).toBeUndefined();
  expect(pick(-0.05)).toBeUndefined();
  const nearby = pick(-0.5);
  expect(nearby.x).toBeCloseTo(x, 6);
  expect(nearby.z).toBeCloseTo(z - eyeHeight * Math.sqrt(3) * 2, 6);
});
