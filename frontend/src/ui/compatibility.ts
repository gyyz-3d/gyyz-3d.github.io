// Run before hydration, including on browsers too old to parse the app bundle.
// This script contains no interpolated user or URL data.
export const compatibilityCheck = `
(function () {
  function unsupported() {
    location.replace(document.documentElement.lang === 'en' ? '/en/unsupported/' : '/unsupported/');
  }
  if (!window.ResizeObserver || !window.AbortSignal ||
      !AbortSignal.prototype.throwIfAborted || !document.createElement('dialog').showModal) {
    unsupported();
    return;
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
  }
  try {
    if (navigator.gpu && navigator.gpu.requestAdapter) {
      navigator.gpu.requestAdapter().then(function (adapter) {
        if (!adapter) checkGL();
      }, checkGL);
      return;
    }
  } catch (_) {}
  checkGL();
})();
`;
