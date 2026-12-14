"use strict";

try {
  if (localStorage.getItem("studybuddy-theme") === "dark") {
    document.documentElement.dataset.theme = "dark";
  }
} catch {
  // The light theme remains available if browser storage is restricted.
}
