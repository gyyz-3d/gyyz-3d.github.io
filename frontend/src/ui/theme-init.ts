// Set the saved preference before paint. CSS handles the system default.
export const themeInit = `try {
  var theme = localStorage.getItem("campus-theme");
  if (theme === "light" || theme === "dark") document.documentElement.dataset.campusTheme = theme;
} catch (_) {}`;
