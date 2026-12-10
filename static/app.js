const form = document.querySelector("#upload");
const fileInput = form.elements.image;
const modeSelect = form.elements.mode;
const submit = form.querySelector('button[type="submit"]');
const status = document.querySelector("#status");
const preview = document.querySelector("#preview");
const image = document.querySelector("#image-preview");
const results = document.querySelector("#results");
const text = document.querySelector("#recognized-text");
let previewUrl;
let result;

function resetResult() {
  result = null;
  results.hidden = true;
  status.textContent = "";
}

fileInput.addEventListener("change", () => {
  resetResult();
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  const selected = fileInput.files[0];
  preview.hidden = !selected;
  if (selected) {
    previewUrl = URL.createObjectURL(selected);
    image.src = previewUrl;
  } else {
    image.removeAttribute("src");
  }
});

modeSelect.addEventListener("change", resetResult);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  resetResult();
  const data = new FormData(form);
  if (data.get("image").size >= 8 * 1024 * 1024) {
    status.textContent = "Выберите файл меньше 8 МБ.";
    return;
  }
  fileInput.disabled = modeSelect.disabled = submit.disabled = true;
  status.textContent = "Распознаём документ…";
  try {
    const response = await fetch(form.action, { method: "POST", body: data });
    const body = await response.json();
    if (!response.ok) {
      status.textContent = body.error || "Распознавание завершилось ошибкой.";
      return;
    }
    result = body;
    for (const [key, values] of Object.entries(body.entities)) {
      document.getElementById(key).textContent = values.length ? values.join(" · ") : "—";
    }
    text.textContent = body.text || "Текст не обнаружен.";
    results.hidden = false;
    status.textContent = body.text ? "Распознавание завершено." : "Текст не обнаружен.";
  } catch {
    status.textContent = "Не удалось получить ответ сервера. Попробуйте ещё раз.";
  } finally {
    fileInput.disabled = modeSelect.disabled = submit.disabled = false;
  }
});

function download(name, content, type) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

document.querySelector("#download").addEventListener("click", () => {
  if (result) download("entities.json", JSON.stringify(result.entities, null, 2), "application/json");
});

document.querySelector("#download-text").addEventListener("click", () => {
  if (result) download("recognized.txt", result.text, "text/plain;charset=utf-8");
});

document.querySelector("#copy").addEventListener("click", async () => {
  if (!result?.text) return;
  try {
    await navigator.clipboard.writeText(result.text);
    status.textContent = "Текст скопирован.";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(text);
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
    status.textContent = "Текст выделен. Нажмите Ctrl+C или ⌘C, чтобы скопировать.";
  }
});
