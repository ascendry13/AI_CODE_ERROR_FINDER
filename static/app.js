(function () {
  const THEMES = window.LANGUAGE_THEMES || {};
  const languageSelect = document.getElementById("language-select");
  const starterBtn = document.getElementById("starter-btn");
  const analyzeBtn = document.getElementById("analyze-btn");
  const analyzeLabel = document.getElementById("analyze-label");
  const analyzeSpinner = document.getElementById("analyze-spinner");
  const undoBtn = document.getElementById("undo-btn");
  const applyBtn = document.getElementById("apply-btn");
  const copyBtn = document.getElementById("copy-btn");
  const toast = document.getElementById("toast");
  const toastMsg = document.getElementById("toast-msg");
  const toastClose = document.getElementById("toast-close");
  const diffPanel = document.querySelector(".diff-panel");
  const langIcon = document.getElementById("lang-icon");
  const appTitle = document.getElementById("app-title");
  const appTagline = document.getElementById("app-tagline");
  const fileLabel = document.getElementById("file-label");
  const countsBadge = document.getElementById("counts-badge");
  const validationBadge = document.getElementById("validation-badge");
  const problemsList = document.getElementById("problems-list");
  const explanationText = document.getElementById("explanation-text");
  const validationDetail = document.getElementById("validation-detail");
  const detectedLangPill = document.getElementById("detected-lang-pill");

  let editor = null;
  let diffEditor = null;
  let diffOriginalModel = null;
  let diffModifiedModel = null;
  let decorationIds = [];
  let lastFixedCode = "";
  let undoStack = [];
  let loadingTimer = null;

  function showToast(msg) {
    toastMsg.textContent = msg;
    toast.classList.remove("hidden");
  }

  function clearToast() {
    toastMsg.textContent = "";
    toast.classList.add("hidden");
  }

  function triggerSuccessPulse() {
    if (window.SceneController) {
      window.SceneController.triggerSuccess();
    }
    if (diffPanel) {
      diffPanel.classList.remove("success-pulse");
      void diffPanel.offsetWidth;
      diffPanel.classList.add("success-pulse");
    }
  }

  function populateLanguages() {
    for (const [key, cfg] of Object.entries(THEMES)) {
      const opt = document.createElement("option");
      opt.value = key;
      opt.textContent = cfg.label;
      languageSelect.appendChild(opt);
    }
    languageSelect.value = "auto";
  }

  function applyTheme(langKey, loadStarter = false) {
    const cfg = THEMES[langKey] || THEMES.auto;
    document.documentElement.style.setProperty("--accent", cfg.accent);
    document.documentElement.style.setProperty("--accent-2", cfg.accent2);
    document.documentElement.style.setProperty("--bg-tint", cfg.bgTint);

    langIcon.textContent = cfg.icon;
    appTitle.textContent = cfg.title;
    appTagline.textContent = cfg.tagline;
    fileLabel.textContent = cfg.ext;

    if (window.SceneController) {
      window.SceneController.setTheme(cfg.scene);
    }

    if (editor && window.monaco) {
      monaco.editor.setModelLanguage(editor.getModel(), cfg.monacoLang);
      if (loadStarter) {
        editor.setValue(cfg.starterCode);
        clearDiagnostics();
      }
    }
  }

  function clearDiagnostics() {
    if (editor && window.monaco) {
      monaco.editor.setModelMarkers(editor.getModel(), "ai-error-finder", []);
      decorationIds = editor.deltaDecorations(decorationIds, []);
    }
    countsBadge.textContent = "0 errors, 0 warnings";
    countsBadge.classList.remove("has-errors");
    problemsList.innerHTML =
      '<li class="empty-state">Run <strong>Analyze &amp; Fix</strong> to inspect inline errors and warnings.</li>';
  }

  function setLoading(isLoading, langKey) {
    analyzeBtn.disabled = isLoading;
    analyzeSpinner.classList.toggle("hidden", !isLoading);
    if (window.SceneController) {
      window.SceneController.setFixing(isLoading);
    }
    if (loadingTimer) {
      clearInterval(loadingTimer);
      loadingTimer = null;
    }
    if (isLoading) {
      const msgs = (THEMES[langKey] || THEMES.auto).loadingMessages;
      let idx = 0;
      analyzeLabel.textContent = msgs[0] || "Analyzing...";
      loadingTimer = setInterval(() => {
        idx = (idx + 1) % msgs.length;
        analyzeLabel.textContent = msgs[idx];
      }, 1500);
    } else {
      analyzeLabel.textContent = "Analyze & Fix";
    }
  }

  function renderDiagnostics(errors) {
    const model = editor.getModel();
    const lineCount = model.getLineCount();

    const markers = [];
    const decorations = [];
    let errCount = 0;
    let warnCount = 0;

    for (const err of errors) {
      const line = Math.min(Math.max(1, err.line || 1), lineCount);
      const maxCol = model.getLineMaxColumn(line);
      const startCol = err.column ? Math.min(Math.max(1, err.column), maxCol) : 1;
      const isWarn = err.severity === "warning";
      if (isWarn) warnCount++;
      else errCount++;

      markers.push({
        severity: isWarn ? monaco.MarkerSeverity.Warning : monaco.MarkerSeverity.Error,
        startLineNumber: line,
        startColumn: startCol,
        endLineNumber: line,
        endColumn: maxCol,
        message: err.fix ? `${err.message}\nSuggested fix: ${err.fix}` : err.message,
      });

      decorations.push({
        range: new monaco.Range(line, 1, line, 1),
        options: {
          isWholeLine: false,
          glyphMarginClassName: isWarn ? "monaco-warning-glyph" : "monaco-error-glyph",
          glyphMarginHoverMessage: { value: err.message },
        },
      });
    }

    monaco.editor.setModelMarkers(model, "ai-error-finder", markers);
    decorationIds = editor.deltaDecorations(decorationIds, decorations);

    countsBadge.textContent = `${errCount} error${errCount === 1 ? "" : "s"}, ${warnCount} warning${warnCount === 1 ? "" : "s"}`;
    countsBadge.classList.toggle("has-errors", errCount > 0);

    problemsList.innerHTML = "";
    if (errors.length === 0) {
      problemsList.innerHTML = '<li class="empty-state">No errors or warnings found.</li>';
      return;
    }

    for (const err of errors) {
      const li = document.createElement("li");
      li.className = "problem-item";
      li.tabIndex = 0;

      const dot = document.createElement("span");
      dot.className = `sev-dot ${err.severity === "warning" ? "warning" : "error"}`;

      const loc = document.createElement("span");
      loc.className = "problem-loc";
      loc.textContent = `L${err.line}${err.column ? ":" + err.column : ""}`;

      const body = document.createElement("div");
      const msgDiv = document.createElement("div");
      msgDiv.textContent = err.message;
      body.appendChild(msgDiv);
      if (err.fix) {
        const fixDiv = document.createElement("div");
        fixDiv.className = "problem-fix";
        fixDiv.textContent = `Fix: ${err.fix}`;
        body.appendChild(fixDiv);
      }

      li.append(dot, loc, body);
      const jump = () => {
        editor.revealLineInCenter(err.line);
        editor.setPosition({ lineNumber: err.line, column: err.column || 1 });
        editor.focus();
      };
      li.addEventListener("click", jump);
      li.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          jump();
        }
      });
      problemsList.appendChild(li);
    }
  }

  function renderValidation(validation) {
    if (!validation || !validation.checked) {
      validationBadge.textContent = "Not checked";
      validationBadge.className = "val-badge neutral";
      validationDetail.textContent = validation?.message || "";
      return;
    }
    if (validation.valid) {
      validationBadge.textContent = `Valid (${validation.tool})`;
      validationBadge.className = "val-badge valid";
    } else {
      validationBadge.textContent = `Invalid (${validation.tool})`;
      validationBadge.className = "val-badge invalid";
    }
    validationDetail.textContent = `${validation.tool}: ${validation.message}`;
  }

  function updateDiffView(originalCode, fixedCode, langKey) {
    if (!diffEditor || !window.monaco) return;
    const monacoLang = (THEMES[langKey] || THEMES.auto).monacoLang;
    const prevOrig = diffOriginalModel;
    const prevMod = diffModifiedModel;
    diffOriginalModel = monaco.editor.createModel(originalCode, monacoLang);
    diffModifiedModel = monaco.editor.createModel(fixedCode, monacoLang);
    diffEditor.setModel({ original: diffOriginalModel, modified: diffModifiedModel });
    if (prevOrig) prevOrig.dispose();
    if (prevMod) prevMod.dispose();
  }

  async function runAnalyze() {
    if (!editor) return;
    clearToast();
    const code = editor.getValue();
    const lang = languageSelect.value;

    if (!code.trim()) {
      showToast("Please enter some code to analyze.");
      return;
    }
    if (code.length > 8000) {
      showToast("Code exceeds the 8,000-character limit.");
      return;
    }

    setLoading(true, lang);
    try {
      const resp = await fetch("/fix", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code, language: lang }),
      });
      const data = await resp.json().catch(() => ({}));
      if (!resp.ok) {
        throw new Error(data.detail || `Request failed with HTTP ${resp.status}`);
      }

      lastFixedCode = data.fixed_code;
      const resolvedKey = THEMES[data.language] ? data.language : lang;

      detectedLangPill.textContent = `Detected: ${data.language}`;
      detectedLangPill.classList.remove("hidden");

      renderDiagnostics(data.errors || []);
      updateDiffView(code, data.fixed_code, resolvedKey);
      renderValidation(data.validation);
      explanationText.textContent = data.explanation || "Analysis complete.";

      applyBtn.disabled = !lastFixedCode;
      copyBtn.disabled = !lastFixedCode;

      triggerSuccessPulse();
    } catch (err) {
      showToast(err.message || "Failed to reach the analysis server.");
    } finally {
      setLoading(false, lang);
    }
  }

  function initMonaco() {
    if (typeof require === "undefined") {
      showToast("Monaco Editor failed to load from CDN.");
      return;
    }
    require.config({
      paths: { vs: "https://cdn.jsdelivr.net/npm/monaco-editor@0.52.0/min/vs" },
    });
    require(["vs/editor/editor.main"], () => {
      const initialCfg = THEMES.auto;
      editor = monaco.editor.create(document.getElementById("monaco-editor"), {
        value: initialCfg.starterCode,
        language: initialCfg.monacoLang,
        theme: "vs-dark",
        automaticLayout: true,
        minimap: { enabled: true },
        lineNumbers: "on",
        matchBrackets: "always",
        glyphMargin: true,
        fontSize: 13.5,
        scrollBeyondLastLine: false,
      });

      diffEditor = monaco.editor.createDiffEditor(document.getElementById("monaco-diff"), {
        theme: "vs-dark",
        readOnly: true,
        automaticLayout: true,
        renderSideBySide: true,
        scrollBeyondLastLine: false,
        fontSize: 13,
      });

      updateDiffView(initialCfg.starterCode, initialCfg.starterCode, "auto");

      editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, runAnalyze);
      editor.onDidChangeModelContent(() => {
        clearToast();
      });
      window.__IDE_READY__ = true;
    });
  }

  toastClose.addEventListener("click", clearToast);

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter" && !analyzeBtn.disabled) {
      if (document.activeElement && document.activeElement.closest("#monaco-editor")) {
        return;
      }
      e.preventDefault();
      runAnalyze();
    }
  });

  languageSelect.addEventListener("change", () => {
    clearToast();
    applyTheme(languageSelect.value, true);
    detectedLangPill.classList.add("hidden");
  });

  starterBtn.addEventListener("click", () => {
    applyTheme(languageSelect.value, true);
  });

  analyzeBtn.addEventListener("click", runAnalyze);

  applyBtn.addEventListener("click", () => {
    if (!editor || !lastFixedCode) return;
    undoStack.push(editor.getValue());
    undoBtn.disabled = false;
    editor.setValue(lastFixedCode);
    clearDiagnostics();
    if (window.SceneController) {
      window.SceneController.triggerSuccess();
    }
  });

  undoBtn.addEventListener("click", () => {
    if (!editor || undoStack.length === 0) return;
    const prev = undoStack.pop();
    undoBtn.disabled = undoStack.length === 0;
    editor.setValue(prev);
  });

  copyBtn.addEventListener("click", async () => {
    if (!lastFixedCode) return;
    try {
      await navigator.clipboard.writeText(lastFixedCode);
      copyBtn.textContent = "Copied!";
      setTimeout(() => {
        copyBtn.textContent = "Copy";
      }, 1400);
    } catch {
      showToast("Clipboard copy failed. Please copy from the diff editor.");
    }
  });

  populateLanguages();
  applyTheme("auto", false);
  initMonaco();
})();
