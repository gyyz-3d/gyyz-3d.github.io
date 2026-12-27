import { expect } from "@std/expect";
import {
  OrthographicCamera,
  PerspectiveCamera,
  Raycaster,
  Vector3,
} from "three/webgpu";
import { loadModel } from "../src/scenes/graphics-load";
import {
  bearing,
  edgePosition,
  neighbors,
  showPin,
  sightline,
  zoomDestination,
} from "../src/scenes/campus-navigation";
import { guiyangCampus } from "../src/scenes/guiyang-campus";

const { landmarks } = guiyangCampus("zh", (url) => url);
const stop = (id) => landmarks.find((item) => item.id === id);

Deno.test("the centenary sculpture faces the camera with the library behind it", () => {
  const { target, offset } = stop("centenary");
  const [x, , z] = target;
  const [dx, , dz] = offset;
  const cameraSide = (id) => {
    const [tx, , tz] = stop(id).target;
    return (tx - x) * dx + (tz - z) * dz;
  };
  expect(cameraSide("west")).toBeGreaterThan(0);
  expect(cameraSide("library")).toBeLessThan(0);
});

Deno.test("every campus stop has a return route and is reachable from the gate", () => {
  const reached = new Set(["entrance"]);
  for (const id of reached) {
    expect(neighbors.get(id).size).toBeGreaterThanOrEqual(2);
    for (const to of neighbors.get(id)) {
      expect(to).not.toBe(id);
      expect(neighbors.get(to).has(id)).toBe(true);
      reached.add(to);
    }
  }
  expect([...reached].sort()).toEqual(landmarks.map((v) => v.id).sort());
  expect(neighbors.get("entrance")).toEqual(
    new Set(["admin", "dezhong", "courts"]),
  );
  expect(neighbors.get("admin").has("academy")).toBe(true);
  expect(neighbors.get("skybridge")).toEqual(new Set(["courts", "senxun"]));
  expect(neighbors.get("courts").has("senxun")).toBe(true);
});

Deno.test("turning the camera rotates the ground bearing, including for places behind the eye", () => {
  const aim = new Vector3(0, 0, 0);
  for (const camera of [new PerspectiveCamera(), new OrthographicCamera()]) {
    camera.position.set(0, 20, 30);
    expect(bearing(camera, aim, [0, 15, -80])).toBeCloseTo(0);
    expect(bearing(camera, aim, [90, 0, 0])).toBeCloseTo(Math.PI / 2);
    expect(bearing(camera, aim, [0, 0, 90])).toBeCloseTo(Math.PI);
    camera.position.set(8, 1, 0);
    expect(bearing(camera, aim, [0, 15, -80])).toBeCloseTo(Math.PI / 2);
    expect(bearing(camera, aim, [0, 0, 90])).toBeCloseTo((3 * Math.PI) / 2);
  }
});

Deno.test("edge buttons stay inside a short phone view and clear other controls", () => {
  const occupied = [
    { x: 24, y: 24, w: 22, h: 22 },
    { x: 300, y: 96, w: 22, h: 22 },
  ];
  for (const angle of [0, 0.1, -Math.PI / 2, Math.PI]) {
    const box = edgePosition(angle, 325, 122, occupied);
    expect(box.x).toBeGreaterThanOrEqual(22);
    expect(box.x).toBeLessThan(303);
    expect(box.y).toBeGreaterThanOrEqual(22);
    expect(box.y).toBeLessThan(100);
    for (const { x, y } of occupied) {
      expect(
        Math.max(Math.abs(box.x - x), Math.abs(box.y - y)),
      ).toBeGreaterThanOrEqual(44);
    }
    occupied.push(box);
  }
});

async function load(name) {
  const file = new URL(
    `../public/campus-preview/guiyang-${name}.glb`,
    import.meta.url,
  );
  const { scene } = await loadModel(
    Deno.readFile(file).then((bytes) => new Response(bytes)),
    new AbortController().signal,
    () => {},
  );
  scene.updateMatrixWorld(true);
  return scene;
}

Deno.test("Dezhong's paired windows stay recessed below both rooflines in both models", async () => {
  const c = Math.cos(0.075),
    s = Math.sin(0.075);
  // Sample the masonry between floors and the roof behind each railing.
  const point = (east, y, south) =>
    new Vector3(226 + east * c - south * s, y, 489 + east * s + south * c);
  for (const name of ["yizhong", "courts"]) {
    const model = await load(name);
    const bay = (south) => {
      const wall = new Raycaster(
        point(36, 15.3, south),
        new Vector3(-c, 0, -s),
      );
      const roof = new Raycaster(point(29, 25, south), new Vector3(0, -1, 0));
      return {
        depth: wall.intersectObject(model)[0].distance,
        height: roof.intersectObject(model)[0].point.y,
      };
    };
    const middle = bay(32);
    for (const end of [bay(38.5), bay(26.5)]) {
      expect(middle.depth).toBeGreaterThan(end.depth + 1);
      expect(middle.height).toBeLessThan(end.height - 0.25);
    }
  }
});

Deno.test("the Yiqun passage and the road under the glass walkway remain open at both levels", async () => {
  const overview = await load("yizhong");
  for (
    const [name, x, z, yaw, height, halfWidth, length] of [
      ["plaza", 291, 458, 0.035, 3.5, 4, 28],
      ["courts", 397.5, 500, Math.atan2(5, 104), 3, 3, 40],
    ]
  ) {
    const north = new Vector3(Math.sin(yaw), 0, -Math.cos(yaw));
    for (const model of [overview, await load(name)]) {
      for (const side of [-halfWidth, 0, halfWidth]) {
        const origin = new Vector3(
          x + side * Math.cos(yaw),
          height,
          z + side * Math.sin(yaw),
        );
        if (name === "plaza") origin.addScaledVector(north, -length / 2);
        const through = new Raycaster(origin, north, 0, length);
        expect(through.intersectObject(model)).toHaveLength(0);
        // A missing building must not pass the clearance check.
        const below = origin
          .clone()
          .addScaledVector(north, name === "plaza" ? 14 : 27);
        const roof = new Raycaster(below, new Vector3(0, 1, 0), 0, 6);
        expect(roof.intersectObject(model).length).toBeGreaterThan(0);
      }
    }
  }
});

Deno.test("secondary gates keep the drive clear and replace both piers at the same position", async () => {
  const overview = await load("yizhong");
  for (
    const [id, x, y, z, yaw] of [
      ["daxia-gate", 500, 0, 586, 0.05],
      ["zhongshan-gate", 54, -3.01, 44, Math.PI / 2],
      ["shiyuan-gate", 50, 0, 475, Math.PI / 2],
    ]
  ) {
    const { zone } = stop(id);
    const detail = await load(zone);
    const across = new Vector3(Math.cos(yaw), 0, Math.sin(yaw));
    const inward = new Vector3(Math.sin(yaw), 0, -Math.cos(yaw));
    for (
      const campus of [
        overview.children,
        [
          ...overview.children.filter((node) => node.name !== "zone_" + zone),
          detail,
        ],
      ]
    ) {
      for (const side of [-6, -3.4, 0, 3.4, 6]) {
        const origin = new Vector3(x, y + 2, z)
          .addScaledVector(inward, -5)
          .addScaledVector(across, side);
        const hits = new Raycaster(origin, inward, 0, 10).intersectObjects(
          campus,
        );
        if (Math.abs(side) === 6) expect(hits[0].distance).toBeCloseTo(4.3, 1);
        else expect(hits).toHaveLength(0);
      }
    }
  }
});

Deno.test("the bridge and Yiqun steps frame different parts of the garden", async () => {
  const overview = await load("yizhong");
  const through = (eye, objects, [x, y, z]) => {
    const subject = new Vector3(x, y, z);
    const ray = new Raycaster(eye, subject.clone().sub(eye).normalize());
    const [hit] = ray.intersectObjects(objects);
    return hit.point.distanceTo(subject) < .25;
  };
  const heart = stop("yongxin").target;
  const gate = stop("bi-garden").target;
  const sand = stop("yiqun-model").target;
  expect(gate[0]).toBeLessThan(heart[0]);
  expect(Math.abs(heart[0] - sand[0] - (sand[2] - heart[2]) * Math.tan(.035)))
    .toBeLessThan(.25);
  for (
    const [id, seeAcademy] of [["spring-fruit", false], ["yiqun-model", true]]
  ) {
    const { closeup: { target, offset }, zone } = stop(id);
    const eye = new Vector3(...target).add(new Vector3(...offset));
    const visible = [
      ...overview.children.filter((node) => node.name !== "zone_" + zone),
      await load(zone),
    ];
    // Finial, eave, left door of the academy and the moon-gate plaque.
    expect(through(eye, visible, [289.38, 8.25, 414.94])).toBe(true);
    expect(through(eye, visible, [288.5, 6.12, 417.8])).toBe(true);
    expect(through(eye, visible, [298.18, 6.47, 410.35])).toBe(seeAcademy);
    expect(through(eye, visible, [gate[0], 4.68, 431.38])).toBe(false);
  }
  const exit = new Vector3(291.14, 3.18, 454);
  for (
    const point of [[293.4, 1.63, 425.55], [302.86, 9.18, 410.72], [
      gate[0],
      4.68,
      431.38,
    ]]
  ) {
    expect(through(exit, overview.children, point)).toBe(true);
  }
});

Deno.test("the moon gate stands left of the Yiqun axis and frames the potted pine in both models", async () => {
  const overview = await load("yizhong");
  for (const name of ["yizhong", "garden", "bi-garden"]) {
    const model = name === "yizhong" ? overview.children : [
      ...overview.children.filter((node) => node.name !== "zone_" + name),
      await load(name),
    ];
    // A clear passage under the arch, bordered by solid plaster and a lintel.
    for (
      const [x, y, open] of [
        [276, 1.1, true],
        [276.6, 2.4, true],
        [275.4, 2.4, true],
        [278.08, 2.25, false],
        [273.92, 2.25, false],
        [276, 4.68, false],
        ...(name === "bi-garden"
          ? [[276.84, 2.4, false], [275.16, 2.4, false]]
          : []),
      ]
    ) {
      const ray = new Raycaster(
        new Vector3(x, y, 431.75),
        new Vector3(0, 0, -1),
        0,
        1.4,
      );
      expect(ray.intersectObjects(model).length === 0).toBe(open);
    }
    const pedestal = new Raycaster(
      new Vector3(stop("bi-garden").target[0], 1.17, 431.75),
      new Vector3(0, 0, -1),
    );
    expect(pedestal.intersectObjects(model)[0].distance).toBeCloseTo(2.62, 1);
    // The frontal view must clear the head on the way to the gable.
    // On the detail mesh also check both lanterns through the left door.
    const statue = stop("li-duanfen");
    const hall = stop("academy");
    for (
      const [{ target, offset }, x, y, z] of [
        ...(name === "garden"
          ? [
            [hall.closeup, 300.76, 6.21, 409.85],
            [hall.closeup, 301.29, 6.39, 409.75],
          ]
          : []),
        [stop("bi-garden"), 276, 4.68, 431.38],
        ...[3.03, 2.44, 1.85, 1.26].map((y) => [
          stop("centenary-roots"),
          284.48,
          y,
          421.92,
        ]),
        ...[statue, statue.closeup].map((pose) => [pose, 295.55, 3.85, 426.04]),
        ...[1.13, 0.83].map((y) => [statue, 295.55, y, 426.25]),
        ...[hall, hall.closeup, statue].map((pose) => [
          pose,
          302.86,
          9.18,
          410.72,
        ]),
      ]
    ) {
      const eye = new Vector3(...target).add(new Vector3(...offset));
      const point = new Vector3(x, y, z);
      const ray = new Raycaster(eye, point.clone().sub(eye).normalize());
      const [hit] = ray.intersectObjects(model);
      expect(hit.point.distanceTo(point)).toBeLessThan(0.24);
    }
  }
});

Deno.test("the grove and cherry walk keep the pavilion entrance and far steps in view", async () => {
  const overview = await load("yizhong");
  for (
    const [id, points] of [
      // The plaque and both front posts, behind the trees lining the path.
      ["yiqi", [[202.94, 3.32, 318], [203.23, 2, 316.92], [203.23, 2, 319.08]]],
      // The far stair and the bases of two cherry trees beyond the first bed.
      ["zhuguang", [[553.05, 0.55, 390.3], [557.4, 0.55, 402], [
        557.4,
        0.55,
        397.72,
      ]]],
    ]
  ) {
    const { target, offset, zone } = stop(id);
    const eye = new Vector3(...target).add(new Vector3(...offset));
    const scene = [
      ...overview.children.filter((node) => node.name !== "zone_" + zone),
      await load(zone),
    ];
    for (const point of points) {
      const focus = new Vector3(...point);
      const ray = new Raycaster(eye, focus.clone().sub(eye).normalize());
      const [hit] = ray.intersectObjects(scene);
      expect(hit.point.distanceTo(focus)).toBeLessThan(0.32);
    }
  }
});

Deno.test("northern close-ups keep signs, the bronze and the opposite bank in view", async () => {
  const overview = await load("yizhong");
  const zones = new Map();
  function firstHit(active, pose, point) {
    const eye = new Vector3(...pose.target).add(new Vector3(...pose.offset));
    const ray = new Raycaster(eye, point.clone().sub(eye).normalize());
    const [hit] = ray.intersectObjects([
      ...overview.children.filter((node) => node.name !== "zone_" + active),
      zones.get(active),
    ]);
    return hit.distance - eye.distanceTo(point);
  }
  for (
    const [id, close, x, y, z, clearance = 0] of [
      ["campus-supermarket", false, 87.148, 3.3, 153.876],
      ["campus-supermarket", false, 98.619, 3.3, 153.408],
      ["campus-supermarket", true, 110.728, 2.28, 143.326],
      ["hall-2", false, 96.21, 5.83, 99.37],
      ["hall-3", false, 110.728, 2.28, 143.326],
      ["clinic", true, 205.11, 3.66, 184.66],
      ["dorm-4", true, 242.425, 2.93, 74.43],
      ["changhong-boya", false, 181, 2.4, 129.45],
      ["changhong-boya", true, 181, 1.62, 129.96],
      ["lake", true, 304.74, 3.03, 57.6],
      ["lake", true, 340, 16.32, -14.8],
      ["faculty-residence", true, 340, 13, -14.8],
      // The camera sees past each threshold into the recess.
      ["campus-supermarket", false, 101.129, 0.41, 152.144, 1.5],
      ["hall-3", false, 110.474, 0.26, 143.256, 1.5],
      ["dorm-4", true, 242.09, 1.5, 74.98, 12],
    ]
  ) {
    const view = stop(id);
    const active = view.zone;
    if (!zones.has(active)) zones.set(active, await load(active));
    const gap = firstHit(
      active,
      close ? view.closeup : view,
      new Vector3(x, y, z),
    );
    if (clearance) expect(gap).toBeGreaterThan(clearance);
    else expect(Math.abs(gap)).toBeLessThan(0.2);
  }
});

Deno.test("the real Yiqun facade blocks the academy, including during the detail swap", async () => {
  const model = await load("yizhong");
  const plaza = await load("plaza");
  const { target, offset } = stop("admin");
  const camera = new PerspectiveCamera(50, 1.5, 0.1, 3000);
  camera.position.set(...target).add(new Vector3(...offset));
  camera.lookAt(...target);
  camera.updateMatrixWorld(true);
  const project = (...solids) =>
    sightline(camera, solids)(stop("academy").anchor, "academy");
  expect(project()).toBeDefined();
  expect(project(model)).toBeUndefined();
  model.getObjectByName("zone_plaza").visible = false;
  expect(project(model)).toBeDefined();
  expect(project(model, plaza)).toBeUndefined();
});

Deno.test("only the selected group exposes child pins, regardless of adjacency or lens", () => {
  const childPins = landmarks.filter((pin) => pin.parent);
  for (const pin of childPins) {
    expect(showPin(pin)).toBe(false);
    expect(showPin(pin, pin.area)).toBe(false);
    for (const selected of landmarks) {
      expect(showPin(pin, selected.area, selected)).toBe(
        pin.parent === selected.id,
      );
    }
  }
  expect(showPin(stop("dezhong"), "study", stop("entrance"))).toBe(true);
  expect(showPin(stop("west-football"), "west")).toBe(false);
  expect(showPin(stop("west-football"), "west", stop("west"))).toBe(true);
  expect(showPin(stop("residences"), "life", stop("dorm-1"))).toBe(false);
});

Deno.test("zoom changes only one level and leaves a neutral range around the new pose", () => {
  expect(zoomDestination(1.6, undefined, undefined, "life")).toBeUndefined();
  expect(zoomDestination(2, undefined, undefined, "life")).toBe("area-life");
  expect(zoomDestination(2, "life", undefined, "residences")).toBe(
    "residences",
  );
  expect(zoomDestination(2, "life", undefined, undefined)).toBeUndefined();
  expect(zoomDestination(3, "life", stop("residences"), "dorm-1")).toBe(
    "dorm-1",
  );
  expect(zoomDestination(3, "life", stop("dorm-1"), "dorm-2")).toBeUndefined();
  expect(zoomDestination(0.8, "life", stop("residences"))).toBeUndefined();
  expect(zoomDestination(0.7, "life", stop("dorm-1"))).toBe("residences");
  expect(zoomDestination(0.7, "life", stop("residences"))).toBe("area-life");
  expect(zoomDestination(0.7, "life")).toBe("overview");
  expect(zoomDestination(0.7)).toBeUndefined();
});
