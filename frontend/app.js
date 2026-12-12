const EXAMPLES = [
  "for i in range(5)\n    pritn(i)",
  "def greet(name):\n    print('Hello, ' + name",
  "if x = 10:\nprint('ten')"
];

const metaApi = document.querySelector('meta[name="api-base-url"]');
const API_BASE = (window.API_BASE_URL || (metaApi && metaApi.content) || "").replace(/\/$/, "");

const codeInput = document.getElementById("code-input");
const charCount = document.getElementById("char-count");
const fixBtn = document.getElementById("fix-btn");
const fixBtnText = document.getElementById("fix-btn-text");
const fixSpinner = document.getElementById("fix-spinner");
const clearBtn = document.getElementById("clear-btn");
const errorBanner = document.getElementById("error-banner");
const resultSection = document.getElementById("result-section");
const validBadge = document.getElementById("valid-badge");
const changedCount = document.getElementById("changed-count");
const explanationText = document.getElementById("explanation-text");
const originalView = document.getElementById("original-view");
const fixedView = document.getElementById("fixed-view");
const copyBtn = document.getElementById("copy-btn");

let lastFixedCode = "";

function updateCharCount() {
  const len = codeInput.value.length;
  charCount.textContent = `${len} / 4000`;
  charCount.style.color = len > 4000 ? "#ef4444" : "";
}

function showError(message) {
  errorBanner.textContent = message;
  errorBanner.classList.remove("hidden");
}

function clearError() {
  errorBanner.textContent = "";
  errorBanner.classList.add("hidden");
}

function setLoading(loading) {
  fixBtn.disabled = loading;
  fixBtnText.textContent = loading ? "Fixing..." : "Fix Code";
  fixSpinner.classList.toggle("hidden", !loading);
}

function renderLines(container, code, highlightSet, highlightClass) {
  container.innerHTML = "";
  const lines = code.split("\n");
  lines.forEach((line, idx) => {
    const lineNo = idx + 1;
    const row = document.createElement("div");
    row.className = "code-line" + (highlightSet.has(lineNo) ? ` ${highlightClass}` : "");

    const numSpan = document.createElement("span");
    numSpan.className = "line-num";
    numSpan.textContent = String(lineNo);

    const textSpan = document.createElement("span");
    textSpan.className = "line-text";
    textSpan.textContent = line;

    row.appendChild(numSpan);
    row.appendChild(textSpan);
    container.appendChild(row);
  });
}

async function handleFix() {
  clearError();
  const code = codeInput.value;

  if (!code.trim()) {
    showError("Please enter or select a Python snippet first.");
    return;
  }
  if (code.length > 4000) {
    showError("Code exceeds the 4000-character limit. Please shorten your snippet.");
    return;
  }

  setLoading(true);
  try {
    const resp = await fetch(`${API_BASE}/fix`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });

    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      throw new Error(data.detail || `Request failed with status ${resp.status}`);
    }

    lastFixedCode = data.fixed_code;
    const changedSet = new Set(data.changed_lines || []);

    validBadge.textContent = data.is_valid_python ? "Valid Python" : "Syntax Error Remains";
    validBadge.className = "badge " + (data.is_valid_python ? "valid" : "invalid");
    changedCount.textContent = `${changedSet.size} line(s) changed`;
    explanationText.textContent = data.explanation || "No explanation available.";

    renderLines(originalView, code, changedSet, "highlight-orig");
    renderLines(fixedView, data.fixed_code, changedSet, "highlight-fixed");
    resultSection.classList.remove("hidden");
  } catch (err) {
    showError(err.message || "Could not connect to the backend service.");
  } finally {
    setLoading(false);
  }
}

document.querySelectorAll(".example-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const idx = Number(btn.dataset.example);
    codeInput.value = EXAMPLES[idx] || "";
    updateCharCount();
    clearError();
  });
});

codeInput.addEventListener("input", updateCharCount);
codeInput.addEventListener("keydown", (e) => {
  if (e.key === "Tab") {
    e.preventDefault();
    const start = codeInput.selectionStart;
    const end = codeInput.selectionEnd;
    codeInput.value = codeInput.value.slice(0, start) + "    " + codeInput.value.slice(end);
    codeInput.selectionStart = codeInput.selectionEnd = start + 4;
    updateCharCount();
  }
});

fixBtn.addEventListener("click", handleFix);
clearBtn.addEventListener("click", () => {
  codeInput.value = "";
  updateCharCount();
  clearError();
  resultSection.classList.add("hidden");
});

copyBtn.addEventListener("click", async () => {
  if (!lastFixedCode) return;
  try {
    await navigator.clipboard.writeText(lastFixedCode);
    copyBtn.textContent = "Copied!";
    setTimeout(() => {
      copyBtn.textContent = "Copy Fixed Code";
    }, 1500);
  } catch {
    showError("Clipboard copy failed. Please copy manually.");
  }
});

updateCharCount();
