import { expect } from "@std/expect";
import { allowed, payload, track } from "../src/analytics";
Deno.test("analytics only recognizes public paths, never untrusted fragments or params", () => {
  for (
    const path of [
      "/tour/?q=student",
      "/old/#landmark=old-main",
      "/guides/unknown/",
      "/people/name/",
    ]
  ) {
    expect(payload("page_view", path)).toBeUndefined();
  }
  const page = payload("page_view", "/en/old/");
  expect(page.referrer).toBe("");
  expect(page.name).toBeUndefined();
  expect(payload("tour_ready", "/en/old/tour/").name).toBe("tour_ready");
  expect(payload("share_arrival", "/guides/nanming-lake/").url).toBe(
    "https://gyyz-3d.github.io/guides/nanming-lake/",
  );
  expect(payload("page_view", "/en/old/guides/").title).toBe("/en/old/guides/");
  expect(allowed()).toBe(false);
  expect(() => track("page_view")).not.toThrow();
});
