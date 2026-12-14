"use strict";

function setupUpload(form) {
  const dropzone = form.querySelector("[data-dropzone]");
  const picker = form.querySelector("#material-file");
  const textarea = form.querySelector("#material-text");
  const modeField = form.querySelector("[data-input-mode]");
  const feedback = form.querySelector("[data-file-error]");
  const submit = form.querySelector("[data-upload-submit]");
  const submitLabel = form.querySelector("[data-submit-label]");
  const readyLabel = submitLabel.textContent;
  const maximumBytes = 5 * 1024 * 1024;
  const defaultLabel = form.querySelector("[data-file-name]").cloneNode(true);

  function validateFile(file) {
    if (!file) return form.dataset.missingFile;
    if (!/\.(pdf|docx|txt)$/i.test(file.name)) return form.dataset.fileFormat;
    if (file.size === 0) return form.dataset.emptyFile;
    if (file.size > maximumBytes) return form.dataset.largeFile;
    return "";
  }

  function showFeedback(message) {
    feedback.textContent = message;
    feedback.hidden = !message;
  }

  function updateFile() {
    const file = picker.files[0];
    const label = form.querySelector("[data-file-name]");
    if (file) {
      label.textContent = file.name;
    } else {
      label.replaceWith(defaultLabel.cloneNode(true));
    }
    showFeedback(file ? validateFile(file) : "");
  }

  for (const button of form.querySelectorAll("[data-mode]")) {
    button.addEventListener("click", () => {
      const mode = button.dataset.mode;
      modeField.value = mode;
      for (const choice of form.querySelectorAll("[data-mode]")) {
        choice.setAttribute("aria-pressed", String(choice === button));
      }
      for (const entry of form.querySelectorAll("[data-entry]")) {
        entry.hidden = entry.dataset.entry !== mode;
      }
      picker.disabled = mode !== "file";
      textarea.disabled = mode !== "text";
      showFeedback("");
    });
  }

  picker.addEventListener("change", updateFile);
  dropzone.addEventListener("dragover", (event) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = "copy";
    dropzone.classList.add("is-dragging");
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("is-dragging"));
  dropzone.addEventListener("drop", (event) => {
    event.preventDefault();
    dropzone.classList.remove("is-dragging");
    if (event.dataTransfer.files.length !== 1) {
      showFeedback(form.dataset.oneFile);
      return;
    }
    picker.files = event.dataTransfer.files;
    updateFile();
  });
  form.addEventListener("submit", (event) => {
    const fileMode = modeField.value === "file";
    const error = fileMode ? validateFile(picker.files[0]) :
      (textarea.value.trim() ? "" : form.dataset.missingText);
    if (error) {
      event.preventDefault();
      showFeedback(error);
      (fileMode ? picker : textarea).focus();
      return;
    }
    submit.disabled = true;
    submit.setAttribute("aria-busy", "true");
    submitLabel.textContent = submitLabel.dataset.pending;
  });
  window.addEventListener("pageshow", () => {
    submit.disabled = false;
    submit.removeAttribute("aria-busy");
    submitLabel.textContent = readyLabel;
  });
  document.querySelector("[data-upload-error]")?.focus();
}

function setupDeck(deck) {
  const cards = Array.from(deck.querySelectorAll("[data-card]"));
  const buttons = Array.from(deck.querySelectorAll("[data-card-step]"));
  const status = deck.querySelector("[data-deck-status]");
  let current = 0;

  function displayCard(index) {
    cards[current].hidden = true;
    cards[current].querySelector("details").open = false;
    current = index;
    cards[current].hidden = false;
    status.textContent = status.dataset.format.replace("{current}", String(current + 1)).replace("{total}", String(cards.length));
    buttons[0].disabled = current === 0;
    buttons[1].disabled = current === cards.length - 1;
  }

  cards.forEach((card) => { card.hidden = true; });
  buttons.forEach((button) => button.addEventListener("click", () => {
    const index = current + Number(button.dataset.cardStep);
    if (index >= 0 && index < cards.length) displayCard(index);
  }));
  if (cards.length > 1) deck.querySelector("[data-deck-controls]").hidden = false;
  displayCard(0);
}

function setupChat(form) {
  const input = form.querySelector("[name=question]");
  const submit = form.querySelector("button[type=submit]");
  const log = document.querySelector("[data-chat-log]");
  const csrf = form.querySelector("[name=csrf_token]").value;

  function appendMessage(type, text) {
    const message = document.createElement("div");
    message.classList.add("chat-message", type);
    const line = document.createElement("p");
    line.textContent = text;
    message.append(line);
    log.append(message);
    log.scrollTop = log.scrollHeight;
    return message;
  }

  document.querySelector("[data-example-question]").addEventListener("click", (event) => {
    if (submit.disabled) return;
    input.value = event.currentTarget.dataset.exampleQuestion;
    form.requestSubmit();
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (submit.disabled) return;
    const question = input.value.trim();
    if (question.length < 2) {
      input.focus();
      return;
    }
    log.querySelector("[data-chat-intro]")?.remove();
    appendMessage("user", question);
    input.value = "";
    submit.disabled = true;
    form.setAttribute("aria-busy", "true");
    const pending = appendMessage("assistant", form.dataset.pending);
    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: {"Content-Type": "application/json", "X-CSRF-Token": csrf},
        body: JSON.stringify({question}),
        signal: AbortSignal.timeout(21000),
      });
      const data = await response.json();
      if (!response.ok) {
        appendMessage("error", data.error || form.dataset.requestError);
        return;
      }
      const reply = appendMessage("assistant", data.answer || data.message);
      if (data.answer && data.sources.length) {
        const label = document.createElement("p");
        label.className = "chat-citations";
        label.textContent = data.message;
        reply.append(label);
      }
      for (const source of data.sources) {
        const quote = document.createElement("div");
        quote.className = "chat-quote";
        const excerpt = document.createElement("p");
        excerpt.textContent = source.text;
        const link = document.createElement("a");
        link.className = "source-link";
        link.href = source.url;
        link.textContent = source.label;
        quote.append(excerpt, link);
        reply.append(quote);
      }
    } catch {
      appendMessage("error", form.dataset.networkError);
    } finally {
      pending.remove();
      submit.disabled = false;
      form.removeAttribute("aria-busy");
      log.scrollTop = log.scrollHeight;
    }
  });
}

function setupTheme(button) {
  const root = document.documentElement;
  const color = document.querySelector('meta[name="theme-color"]');
  function updateTheme(dark) {
    root.dataset.theme = dark ? "dark" : "light";
    button.setAttribute("aria-pressed", String(dark));
    button.setAttribute("aria-label", dark ? button.dataset.lightLabel : button.dataset.darkLabel);
    button.title = button.getAttribute("aria-label");
    color.content = dark ? "#1a1c30" : "#fbfaf7";
  }
  updateTheme(root.dataset.theme === "dark");
  button.hidden = false;
  button.addEventListener("click", () => {
    updateTheme(root.dataset.theme !== "dark");
    try {
      localStorage.setItem("studybuddy-theme", root.dataset.theme);
    } catch {
      // The current page still uses the selected theme.
    }
  });
}

const uploadForm = document.querySelector("[data-upload-form]");
if (uploadForm) setupUpload(uploadForm);
const deck = document.querySelector("[data-deck]");
if (deck) setupDeck(deck);
const chatForm = document.querySelector("[data-chat-form]");
if (chatForm) setupChat(chatForm);
const themeToggle = document.querySelector("[data-theme-toggle]");
if (themeToggle) setupTheme(themeToggle);
const languageForm = document.querySelector("[data-language-form]");
languageForm?.querySelector("select").addEventListener("change", () => languageForm.requestSubmit());
for (const time of document.querySelectorAll("[data-local-date]")) {
  const date = new Date(time.dateTime);
  if (!Number.isNaN(date.getTime())) time.textContent = date.toLocaleDateString(document.documentElement.dataset.locale);
}
document.querySelector("[data-delete-form]")?.addEventListener("submit", (event) => {
  if (!window.confirm(event.currentTarget.dataset.confirm)) event.preventDefault();
});
