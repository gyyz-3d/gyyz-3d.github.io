import { expect } from "@std/expect";
import { OrthographicCamera, PerspectiveCamera, Vector3 } from "three/webgpu";
import { fly, framing } from "../src/scenes/campus-flight";
import { guiyangCampus } from "../src/scenes/guiyang-campus";

const campus = guiyangCampus("zh", (url) => url);
const stop = (id) => campus.landmarks.find((item) => item.id === id);

function frame(pose) {
  const camera = pose.perspective
    ? new PerspectiveCamera(58)
    : new OrthographicCamera(-80, 80, 50, -50);
  const aim = new Vector3(...pose.target);
  camera.position.copy(aim).add(new Vector3(...pose.offset));
  return framing(camera, aim);
}

Deno.test("a flight resumes at the last visible pose after repeated pauses", () => {
  const flight = fly(frame(stop("entrance")), frame(stop("admin")), 100);
  let now = 100;
  for (const hidden of [3000, 900]) {
    now += 200;
    const eye = flight.sample(now, 1.6).position.clone();
    const pose = flight.current;
    flight.delay(hidden);
    now += hidden;
    expect(flight.sample(now, 1.6).position).toEqual(eye);
    expect(flight.current).toEqual(pose);
  }
  // Only 400 ms of this 650 ms transition were visible.
  expect(flight.sample(now + 249, 1.6)).toBeDefined();
  expect(flight.sample(now + 250, 1.6)).toBeUndefined();
});

Deno.test("campus flights clear nearby roofs and trees before moving sideways", () => {
  for (
    const [aerial, close] of [
      [stop("international"), stop("international").gate],
      [stop("international").closeup, stop("international").gate],
      [stop("international-dining"), stop("intl-services")],
      [stop("international-dining"), stop("international-dining").closeup],
      [stop("entrance"), stop("entrance").closeup],
      ...["dezhong", "courts", "senxun"].flatMap((id) => [
        [stop(id), stop(id).yard],
        [stop(id), stop(id).closeup],
        [stop(id).yard, stop(id).closeup],
      ]),
      [stop("courts"), stop("skybridge")],
      [stop("senxun"), stop("skybridge")],
      [stop("yucui"), stop("yucui").closeup],
      [stop("science"), stop("science").closeup],
      [stop("music"), stop("music").closeup],
      [stop("science"), stop("academy")],
      [stop("music"), stop("academy")],
      [stop("academy"), stop("academy").closeup],
      [stop("academy"), stop("li-duanfen")],
      [stop("library"), stop("library").closeup],
      [stop("plaza-flags"), stop("plaza-flags").closeup],
      [stop("west-flags"), stop("west-flags").closeup],
      [stop("sport"), stop("sport").closeup],
      [stop("west"), stop("history")],
      [stop("east"), stop("basketball")],
      [stop("east"), stop("south-courts")],
      [stop("basketball"), stop("basketball").closeup],
      [stop("lake"), stop("lake").closeup],
      [stop("faculty-residence"), stop("faculty-residence").closeup],
      [stop("changhong-boya"), stop("changhong-boya").closeup],
      [stop("clinic"), stop("clinic").closeup],
      [stop("dorm-4"), stop("dorm-4").closeup],
      [stop("dining"), stop("hall-2")],
      [stop("dining"), stop("hall-3")],
      [stop("dining"), stop("dining").closeup],
    ]
  ) {
    const eye = new Vector3(...close.target).add(new Vector3(...close.offset));
    const top = frame(aerial);
    const near = frame(close);
    for (
      const [start, end, arrival] of [
        [top, near, true],
        [near, top, false],
      ]
    ) {
      const flight = fly(start, end, 0);
      // Near the building the only known clear space is directly above the eye.
      for (const t of [0, 40, 80, 120]) {
        const camera = flight.sample(arrival ? 649 - t : t, 1.6);
        expect(camera.position.x).toBeCloseTo(eye.x, 4);
        expect(camera.position.z).toBeCloseTo(eye.z, 4);
        if (t === 120) expect(camera.position.y).toBeGreaterThan(eye.y + 18);
      }
      expect(flight.sample(650, 1.6)).toBeUndefined();
    }
  }
});

Deno.test("both storefront approaches stay in the forecourt below the roofline", () => {
  const building = frame(stop("intl-services"));
  const doors = frame(stop("intl-services").closeup);
  for (
    const [a, b] of [
      [building, doors],
      [doors, building],
    ]
  ) {
    const flight = fly(a, b, 0);
    for (let t = 0; t < 340; t += 10) {
      const eye = flight.sample(t, 1.6).position;
      // Project onto the arcade normal, measured from the curved wing centre.
      const depth = (eye.x - 599) * Math.sin(0.94) +
        (eye.z - 306) * Math.cos(0.94);
      expect(depth).toBeGreaterThan(10);
      expect(eye.y).toBeGreaterThan(1.5);
      expect(eye.y).toBeLessThan(21);
    }
    expect(flight.sample(340, 1.6)).toBeUndefined();
  }
});

Deno.test("the portrait is a short orbit in front of the bronze in both directions", () => {
  const statue = stop("li-duanfen");
  const front = frame(statue),
    portrait = frame(statue.closeup);
  for (
    const [a, b] of [
      [front, portrait],
      [portrait, front],
    ]
  ) {
    const flight = fly(a, b, 0);
    for (let t = 0; t < 340; t += 10) {
      const eye = flight.sample(t, 1.6).position;
      expect(eye.z).toBeGreaterThan(statue.target[2] + 3);
      expect(eye.y).toBeGreaterThan(2);
      expect(eye.y).toBeLessThan(4.4);
    }
    expect(flight.sample(340, 1.6)).toBeUndefined();
  }
});
