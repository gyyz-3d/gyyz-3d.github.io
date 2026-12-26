// Only serve the verified document during a handoff. Direct visits and other
// game pages keep their normal network behaviour.
self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);
  if (event.request.mode !== "navigate" || url.pathname !== "/game/" ||
      !/^\?lang=(zh|en)$/.test(url.search)) return;
  event.respondWith((async () => {
    const cache = await caches.open("campus-roam-v1");
    const ticket = await cache.match(url.pathname + url.search);
    if (ticket && Date.now() - Number(await ticket.text()) < 60000) {
      await cache.delete(url.pathname + url.search);
      const game = await cache.match("/game/");
      if (game) return game;
    }
    return fetch(event.request);
  })());
});
