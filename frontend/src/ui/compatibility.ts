declare global {
  interface Window {
    campusOverview?: { abort: AbortController; response: Promise<Response> };
  }
}

// Run before hydration, including on browsers too old to parse the app bundle.
// This script contains no interpolated user or URL data.
export const compatibilityCheck = `
(function () {
  function unsupported() {
    location.replace(document.documentElement.lang === 'en' ? '/en/unsupported/' : '/unsupported/');
  }
  if (!window.WebAssembly || !window.ResizeObserver || !window.AbortController || !window.AbortSignal ||
      !AbortSignal.prototype.throwIfAborted) {
    unsupported();
    return;
  }
  var model = document.currentScript.dataset.model;
  function ready() {
    // Start before hydration. Unlike link preload, fetch can revalidate
    // the stable filename even if a previous release is still fresh.
    var abort = new AbortController();
    var response = fetch(model, { signal: abort.signal, cache: 'no-cache' });
    // The viewer handles failures, including a rejection before hydration.
    response.catch(function () {});
    window.campusOverview = { abort: abort, response: response };
    document.documentElement.dataset.campusReady = "true";
    window.dispatchEvent(new Event("campus-ready"));
  }
  function checkGL() {
    var gl;
    try {
      gl = document.createElement('canvas').getContext('webgl2');
    } catch (_) {}
    if (!gl) {
      unsupported();
      return;
    }
    var release = gl.getExtension('WEBGL_lose_context');
    if (release) release.loseContext();
    ready();
  }
  try {
    if (navigator.gpu && navigator.gpu.requestAdapter) {
      navigator.gpu.requestAdapter().then(function (adapter) {
        if (adapter) ready();
        else checkGL();
      }, checkGL);
      return;
    }
  } catch (_) {}
  checkGL();
})();
`;
