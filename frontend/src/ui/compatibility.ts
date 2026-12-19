// Run before hydration, including on browsers too old to parse the app bundle.
// This script contains no interpolated user or URL data.
export const compatibilityCheck = `
(function () {
  function unsupported() {
    location.replace(document.documentElement.lang === 'en' ? '/en/unsupported/' : '/unsupported/');
  }
  if (!window.ResizeObserver || !window.AbortSignal ||
      !AbortSignal.prototype.throwIfAborted) {
    unsupported();
    return;
  }
  function ready() {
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
