/* LinguaLaw — 100% Offline Frontend Application + WebCrypto AES-256-GCM Chat */

const state = {
  uiLang: localStorage.getItem("ll_ui_lang") || "en",
  theme: localStorage.getItem("ll_theme") || "dark",
  scale: parseFloat(localStorage.getItem("ll_scale") || "1"),
  uiStrings: {},
  course: null,
  activeModuleIdx: 0,
  completedModules: new Set(JSON.parse(localStorage.getItem("ll_done_mods") || "[]")),
  lawsCache: {},
  e2ee: {
    ws: null,
    roomId: null,
    keyStr: null,
    cryptoKey: null,
    role: null,
    myLang: "en",
  },
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

function esc(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function api(path, opts = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...opts,
  });
  if (!res.ok) {
    let msg = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      msg = data.detail || msg;
    } catch {}
    throw new Error(msg);
  }
  return res.json();
}

// ── Display & Accessibility Controls ──────────────────────────────────────

function applyDisplayPrefs() {
  document.documentElement.dataset.theme = state.theme;
  document.documentElement.style.setProperty("--scale", String(state.scale));
  localStorage.setItem("ll_theme", state.theme);
  localStorage.setItem("ll_scale", String(state.scale));
}

function setupControls() {
  applyDisplayPrefs();
  $("#ui-lang-select").value = state.uiLang;

  $("#btn-theme-toggle").addEventListener("click", () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    applyDisplayPrefs();
  });

  $("#btn-font-inc").addEventListener("click", () => {
    state.scale = Math.min(1.45, +(state.scale + 0.1).toFixed(2));
    applyDisplayPrefs();
  });

  $("#btn-font-dec").addEventListener("click", () => {
    state.scale = Math.max(0.85, +(state.scale - 0.1).toFixed(2));
    applyDisplayPrefs();
  });

  $("#ui-lang-select").addEventListener("change", async (e) => {
    state.uiLang = e.target.value;
    localStorage.setItem("ll_ui_lang", state.uiLang);
    await loadUiLanguage(state.uiLang);
    renderCourse();
  });

  // Tabs
  $$(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });
}

function switchTab(tabId) {
  $$(".tab-btn").forEach((b) => {
    const active = b.dataset.tab === tabId;
    b.classList.toggle("active", active);
    b.setAttribute("aria-selected", String(active));
  });
  $$(".panel").forEach((p) => {
    const active = p.id === `panel-${tabId}`;
    p.classList.toggle("active", active);
    p.hidden = !active;
  });
}

async function loadUiLanguage(lang) {
  try {
    const data = await api(`/api/ui/${lang}`);
    state.uiStrings = data.strings || {};
    const s = state.uiStrings;
    if (s.app?.title) $("#ui-app-title").textContent = s.app.title;
    if (s.app?.subtitle) $("#ui-app-subtitle").textContent = s.app.subtitle;
    if (s.app?.offline_badge) $("#offline-badge").textContent = s.app.offline_badge;
    if (s.controls?.ui_language) $("#ui-label-ui-lang").textContent = s.controls.ui_language;
    if (s.nav) {
      $("#tab-course").textContent = s.nav.crash_course || "Crash Course";
      $("#tab-dictionary").textContent = s.nav.dictionary || "Dictionary";
      $("#tab-laws").textContent = s.nav.language_laws || "Language Laws";
      $("#tab-sentence").textContent = s.nav.sentence_engine || "Sentence Engine";
      $("#tab-typing").textContent = s.nav.typing_lab || "Typing Lab";
      $("#tab-chat").textContent = s.nav.offline_chat || "Offline Chat";
    }
    if (s.dictionary?.heading) $("#ui-dict-heading").textContent = s.dictionary.heading;
    if (s.dictionary?.search_placeholder) $("#dict-query").placeholder = s.dictionary.search_placeholder;
    if (s.laws?.heading) $("#ui-laws-heading").textContent = s.laws.heading;
    if (s.sentence?.heading) $("#ui-sentence-heading").textContent = s.sentence.heading;
    if (s.typing?.heading) $("#ui-typing-heading").textContent = s.typing.heading;
    if (s.chat?.heading) $("#ui-chat-heading").textContent = s.chat.heading;
  } catch (err) {
    console.warn("UI load error:", err);
  }
}

function pickLang(obj) {
  if (!obj) return "";
  if (typeof obj === "string") return obj;
  return obj[state.uiLang] || obj.en || Object.values(obj)[0] || "";
}

// ── 1. Crash Course ───────────────────────────────────────────────────────

async function loadCourse() {
  try {
    state.course = await api("/api/courses/en-to-hi-crash-60");
    renderCourse();
  } catch (err) {
    $("#course-module-body").innerHTML = `<p class="badge badge-err">Could not load course: ${esc(err.message)}</p>`;
  }
}

function renderCourse() {
  const c = state.course;
  if (!c) return;
  $("#course-audience-badge").textContent = pickLang(c.audience_label);
  $("#course-title").textContent = pickLang(c.title);
  $("#course-subtitle").textContent = pickLang(c.subtitle);

  const total = c.modules.length;
  const done = state.completedModules.size;
  $("#course-progress-text").textContent = `${done} / ${total} Modules Completed`;
  $("#course-progress-fill").style.width = `${Math.round((done / total) * 100)}%`;

  const nav = $("#course-module-nav");
  nav.innerHTML = c.modules
    .map((m, idx) => {
      const isDone = state.completedModules.has(m.id);
      const cls = idx === state.activeModuleIdx ? "btn btn-primary" : "btn";
      return `<button type="button" class="${cls}" data-mod-idx="${idx}">${isDone ? "✓ " : ""}${esc(m.time_range)}: ${esc(pickLang(m.title))}</button>`;
    })
    .join("");

  nav.querySelectorAll("button").forEach((b) => {
    b.addEventListener("click", () => {
      state.activeModuleIdx = Number(b.dataset.modIdx);
      renderCourse();
    });
  });

  const mod = c.modules[state.activeModuleIdx];
  if (!mod) return;

  const isDone = state.completedModules.has(mod.id);
  const lawsHtml = (mod.related_laws || [])
    .map((lid) => `<button type="button" class="chip law-jump" data-law-id="${esc(lid)}">Law: ${esc(lid)}</button>`)
    .join("");

  const conceptsHtml = (mod.key_concepts || [])
    .map((kc) => {
      const exs = (kc.examples || [])
        .map(
          (ex) => `
          <div class="subcard mt-sm">
            <div class="big-script">${esc(ex.devanagari || ex.hindi || "")}</div>
            <div class="roman-line">${esc(ex.roman || "")}</div>
            <div>${esc(ex.en || ex.english || "")}</div>
            ${ex.breakdown ? `<div class="muted small">${esc(ex.breakdown)}</div>` : ""}
          </div>`
        )
        .join("");
      return `
        <div class="entry-card">
          <h4>${esc(pickLang(kc.heading))}</h4>
          <p>${esc(pickLang(kc.body))}</p>
          ${exs}
        </div>`;
    })
    .join("");

  const refRows = (mod.quick_reference || [])
    .map(
      (r) => `
      <tr>
        <td class="big-script" style="font-size:1.25rem">${esc(r.devanagari)}</td>
        <td class="roman-line">${esc(r.roman)}</td>
        <td>${esc(r.english)}</td>
        <td class="muted small">${esc(r.note || "")}</td>
      </tr>`
    )
    .join("");

  const dialoguesHtml = (mod.dialogues || [])
    .map(
      (d) => `
      <div class="entry-card mt-1">
        <h4>Dialogue: ${esc(pickLang(d.title))}</h4>
        ${(d.lines || [])
          .map(
            (ln) => `
            <div class="subcard mt-sm">
              <strong>${esc(ln.speaker)}:</strong>
              <span class="big-script" style="font-size:1.2rem"> ${esc(ln.devanagari)}</span>
              <div class="roman-line">${esc(ln.roman)}</div>
              <div>${esc(ln.english)}</div>
              ${ln.breakdown ? `<div class="muted small">${esc(ln.breakdown)}</div>` : ""}
            </div>`
          )
          .join("")}
      </div>`
    )
    .join("");

  const drillsHtml = (mod.typing_drills || [])
    .map(
      (dr, i) => `
      <div class="drill-card" data-drill-idx="${i}">
        <div class="row-between">
          <strong>Drill ${i + 1}: ${esc(dr.prompt_en)}</strong>
          <span class="muted small">Hint: <code>${esc(dr.hint || dr.expected_roman)}</code></span>
        </div>
        <div class="search-row mt-sm">
          <input type="text" class="drill-input" data-expected-dev="${esc(dr.expected_devanagari)}" data-expected-rom="${esc(dr.expected_roman)}" placeholder="Type phonetically (e.g. ${esc(dr.expected_roman)})..." />
          <button type="button" class="btn btn-sm drill-reveal">Show Answer</button>
        </div>
        <div class="row-between mt-sm">
          <span class="drill-live big-script" style="font-size:1.25rem">—</span>
          <span class="drill-status badge">Type to check</span>
        </div>
      </div>`
    )
    .join("");

  $("#course-module-body").innerHTML = `
    <div class="row-between">
      <div>
        <span class="badge badge-accent">${esc(mod.time_range)}</span>
        <h3 style="margin:0.35rem 0 0">${esc(pickLang(mod.title))}</h3>
        <p class="muted">${esc(pickLang(mod.goal))}</p>
      </div>
      <button type="button" id="btn-toggle-mod-done" class="btn ${isDone ? "btn-primary" : ""}">
        ${isDone ? "✓ Completed" : "Mark Module Complete"}
      </button>
    </div>

    ${lawsHtml ? `<div class="chip-row mb-sm">${lawsHtml}</div>` : ""}

    <div class="stack mt-1">${conceptsHtml}</div>

    ${
      refRows
        ? `<div class="mt-1">
            <h4>Quick Reference Table</h4>
            <div class="table-wrap">
              <table>
                <thead><tr><th>Devanagari</th><th>Phonetic Typing</th><th>English</th><th>Note</th></tr></thead>
                <tbody>${refRows}</tbody>
              </table>
            </div>
          </div>`
        : ""
    }

    ${dialoguesHtml}

    <div class="mt-1">
      <h4>Interactive Phonetic Typing Drills</h4>
      <div class="stack">${drillsHtml}</div>
    </div>
  `;

  $("#btn-toggle-mod-done").addEventListener("click", () => {
    if (state.completedModules.has(mod.id)) {
      state.completedModules.delete(mod.id);
    } else {
      state.completedModules.add(mod.id);
    }
    localStorage.setItem("ll_done_mods", JSON.stringify([...state.completedModules]));
    renderCourse();
  });

  // Jump to Law button
  $$(".law-jump").forEach((btn) => {
    btn.addEventListener("click", async () => {
      switchTab("laws");
      $("#laws-target-select").value = "hi";
      $("#laws-filter").value = btn.dataset.lawId;
      await loadLaws();
    });
  });

  // Live typing drills
  $$(".drill-card").forEach((card) => {
    const input = card.querySelector(".drill-input");
    const live = card.querySelector(".drill-live");
    const status = card.querySelector(".drill-status");
    const reveal = card.querySelector(".drill-reveal");
    const expDev = input.dataset.expectedDev.trim();
    const expRom = input.dataset.expectedRom.trim().toLowerCase();

    let timer = null;
    input.addEventListener("input", () => {
      clearTimeout(timer);
      const val = input.value.trim();
      if (!val) {
        live.textContent = "—";
        status.textContent = "Type to check";
        status.className = "drill-status badge";
        return;
      }
      timer = setTimeout(async () => {
        try {
          const res = await api("/api/transliterate", {
            method: "POST",
            body: JSON.stringify({ text: val, direction: "to_devanagari" }),
          });
          live.textContent = res.devanagari;
          const cleanVal = val.toLowerCase().replace(/[?.!।]/g, "").trim();
          const cleanExpRom = expRom.replace(/[?.!।]/g, "").trim();
          const cleanDev = res.devanagari.replace(/[?.!।]/g, "").trim();
          const cleanExpDev = expDev.replace(/[?.!।]/g, "").trim();
          if (cleanDev === cleanExpDev || cleanVal === cleanExpRom) {
            status.textContent = "✓ Exact Match!";
            status.className = "drill-status badge badge-ok";
          } else {
            status.textContent = "Keep typing...";
            status.className = "drill-status badge badge-warn";
          }
        } catch {}
      }, 140);
    });

    reveal.addEventListener("click", () => {
      input.value = expRom;
      live.textContent = expDev;
      status.textContent = `Answer: ${expDev} (${expRom})`;
      status.className = "drill-status badge badge-accent";
    });
  });
}

// ── 2. Dictionary & Offline Translator ────────────────────────────────────

async function searchDictionary(query) {
  const q = query.trim();
  if (!q) return;
  $("#dict-results").innerHTML = `<p class="muted">Searching offline index...</p>`;
  try {
    const data = await api(`/api/dictionary/search?q=${encodeURIComponent(q)}&limit=20`);
    if (!data.results.length) {
      $("#dict-results").innerHTML = `<p class="muted">No matching entries found for "${esc(q)}".</p>`;
      return;
    }
    $("#dict-results").innerHTML = data.results
      .map((r) => {
        const glosses = (r.glosses || []).slice(0, 4).map((g) => `<li>${esc(g)}</li>`).join("");
        const genderBadge =
          r.gender && r.gender !== "n/a"
            ? `<span class="badge badge-accent">${r.gender === "m" ? "Masc (पु.)" : r.gender === "f" ? "Fem (स्त्री.)" : esc(r.gender)}</span>`
            : "";
        return `
          <div class="entry-card">
            <div class="row-between">
              <div>
                <span class="big-script">${esc(r.word)}</span>
                <span class="roman-line" style="margin-left:0.6rem">${esc(r.roman || "")}</span>
              </div>
              <div class="toolbar">
                ${r.pos ? `<span class="badge">${esc(r.pos)}</span>` : ""}
                ${genderBadge}
                <span class="badge">${esc(r.origin || "dict")}</span>
              </div>
            </div>
            ${r.ipa ? `<div class="muted small">IPA: ${esc(r.ipa)}</div>` : ""}
            <ul style="margin:0.45rem 0 0 1.2rem; padding:0">${glosses}</ul>
          </div>`;
      })
      .join("");
  } catch (err) {
    $("#dict-results").innerHTML = `<p class="badge badge-err">${esc(err.message)}</p>`;
  }
}

function setupDictionaryAndTranslator() {
  $("#dict-search-form").addEventListener("submit", (e) => {
    e.preventDefault();
    searchDictionary($("#dict-query").value);
  });

  $$("[data-dict-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("#dict-query").value = btn.dataset.dictSample;
      searchDictionary(btn.dataset.dictSample);
    });
  });

  $("#btn-tr-swap").addEventListener("click", () => {
    const s = $("#tr-src").value;
    $("#tr-src").value = $("#tr-tgt").value;
    $("#tr-tgt").value = s;
  });

  $("#btn-tr-run").addEventListener("click", async () => {
    const text = $("#tr-input").value.trim();
    if (!text) return;
    $("#tr-engine-badge").textContent = "Translating offline...";
    try {
      const res = await api("/api/translate", {
        method: "POST",
        body: JSON.stringify({
          text,
          source_lang: $("#tr-src").value,
          target_lang: $("#tr-tgt").value,
        }),
      });
      $("#tr-output-box").hidden = false;
      $("#tr-output-text").textContent = res.translated_text;
      $("#tr-output-roman").textContent = res.romanization ? `Phonetic: ${res.romanization}` : "";
      $("#tr-output-meta").textContent =
        res.normalized_source && res.normalized_source !== res.source_text
          ? `Normalized input: ${res.normalized_source} • Engine: ${res.engine}`
          : `Engine: ${res.engine}`;
      $("#tr-engine-badge").textContent = `Engine: ${res.engine}`;
    } catch (err) {
      $("#tr-engine-badge").textContent = `Error: ${err.message}`;
    }
  });
}

// ── 3. Bilingual Language Laws ────────────────────────────────────────────

async function loadLaws() {
  const lang = $("#laws-target-select").value;
  if (!state.lawsCache[lang]) {
    const data = await api(`/api/laws/${lang}`);
    state.lawsCache[lang] = data.laws || [];
  }
  renderLaws();
}

function renderLaws() {
  const lang = $("#laws-target-select").value;
  const mode = $("#laws-display-mode").value;
  const filter = $("#laws-filter").value.trim().toLowerCase();
  const laws = (state.lawsCache[lang] || []).filter((l) => {
    if (!filter) return true;
    const blob = JSON.stringify(l).toLowerCase();
    return blob.includes(filter);
  });

  const renderBi = (obj) => {
    if (!obj) return "";
    if (typeof obj === "string") return esc(obj);
    if (mode === "en") return `<div>${esc(obj.en || "")}</div>`;
    if (mode === "hi") return `<div>${esc(obj.hi || "")}</div>`;
    return `
      <div class="grid-2" style="gap:0.75rem">
        <div><span class="badge">EN</span> ${esc(obj.en || "")}</div>
        <div><span class="badge">हिन्दी</span> ${esc(obj.hi || "")}</div>
      </div>`;
  };

  $("#laws-list").innerHTML = laws
    .map((l) => {
      const exs = (l.examples || [])
        .map(
          (ex) => `
          <div class="subcard mt-sm">
            ${ex.devanagari ? `<div class="big-script" style="font-size:1.25rem">${esc(ex.devanagari)}</div>` : ""}
            ${ex.roman ? `<div class="roman-line">${esc(ex.roman)}</div>` : ""}
            ${ex.en ? `<div><strong>EN:</strong> ${esc(ex.en)}</div>` : ""}
            ${ex.hi ? `<div><strong>HI:</strong> ${esc(ex.hi)}</div>` : ""}
            ${ex.breakdown ? `<div class="muted small">${esc(ex.breakdown)}</div>` : ""}
          </div>`
        )
        .join("");

      return `
        <article class="law-card">
          <div class="row-between">
            <div>
              <span class="badge badge-accent">${esc(l.id)}</span>
              <span class="badge">${esc(l.category || "")}</span>
            </div>
            <span class="muted small">Difficulty: ${esc(l.difficulty || 1)} / 3</span>
          </div>
          <h3 style="margin:0.5rem 0">${renderBi(l.title)}</h3>
          <div class="output-box mt-sm"><strong>Formula:</strong> ${renderBi(l.formula)}</div>
          <div class="mt-sm">${renderBi(l.explanation)}</div>
          <div class="mt-sm"><strong class="badge badge-err">Common Mistake</strong> ${renderBi(l.common_mistake)}</div>
          <div class="mt-sm"><strong class="badge badge-ok">Deterministic Fix Rule</strong> ${renderBi(l.fix_rule)}</div>
          <div class="mt-sm">${exs}</div>
        </article>`;
    })
    .join("");
}

function setupLaws() {
  $("#laws-target-select").addEventListener("change", loadLaws);
  $("#laws-display-mode").addEventListener("change", renderLaws);
  $("#laws-filter").addEventListener("input", renderLaws);
}

// ── 4. Deterministic Grammar Validator & Builder ──────────────────────────

async function runValidate() {
  const lang = $("#val-lang").value;
  const text = $("#val-input").value.trim();
  if (!text) return;
  $("#val-result").innerHTML = `<p class="muted">Checking deterministically...</p>`;
  try {
    const res = await api("/api/grammar/validate", {
      method: "POST",
      body: JSON.stringify({ lang, text }),
    });

    const tokensHtml = (res.tokens || [])
      .map(
        (t) => `
        <span class="slot-chip">
          <span class="role">${esc(t.pos)}</span>
          <span class="val">${esc(t.surface || t.text || "")}</span>
          <span class="muted small">${esc(t.gloss_en || t.gloss_hi || "")}</span>
        </span>`
      )
      .join("");

    const violsHtml = (res.violations || [])
      .map(
        (v) => `
        <div class="subcard mt-sm" style="border-color:var(--err)">
          <span class="badge badge-err">${esc(v.law_id)}</span>
          <div class="mt-sm"><strong>EN:</strong> ${esc(v.message_en)}</div>
          <div><strong>हिन्दी:</strong> ${esc(v.message_hi)}</div>
          <div class="mt-sm"><strong>Fix:</strong> ${esc(v.suggestion)}</div>
        </div>`
      )
      .join("");

    $("#val-result").innerHTML = `
      <div class="law-card ${res.valid ? "valid-box" : "err-box"}">
        <div class="row-between">
          <span class="badge ${res.valid ? "badge-ok" : "badge-err"}">
            ${res.valid ? "✓ VALID SENTENCE" : `✗ ${res.violations.length} GRAMMAR ISSUE(S) FOUND`}
          </span>
          <strong>Score: ${res.score} / 100</strong>
        </div>
        ${
          !res.valid && res.corrected_sentence
            ? `<div class="output-box mt-sm">
                <div class="row-between">
                  <span class="muted small">Deterministic Auto-Fix:</span>
                  <button type="button" id="btn-apply-fix" class="btn btn-sm btn-primary">Apply Auto-Fix</button>
                </div>
                <div class="big-script">${esc(res.corrected_sentence)}</div>
              </div>`
            : ""
        }
        ${violsHtml}
        <div class="mt-sm">
          <div class="muted small mb-sm">Token-by-Token Analysis:</div>
          <div class="pill-row">${tokensHtml}</div>
        </div>
      </div>`;

    const applyBtn = $("#btn-apply-fix");
    if (applyBtn) {
      applyBtn.addEventListener("click", () => {
        $("#val-input").value = res.corrected_sentence;
        runValidate();
      });
    }
  } catch (err) {
    $("#val-result").innerHTML = `<p class="badge badge-err">${esc(err.message)}</p>`;
  }
}

async function setupSentenceEngine() {
  $("#btn-val-run").addEventListener("click", runValidate);
  $$("[data-val-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("#val-lang").value = btn.dataset.valLang;
      $("#val-input").value = btn.dataset.valSample;
      runValidate();
    });
  });

  // Load builder options
  try {
    const opts = await api("/api/grammar/builder/options");
    const fill = (sel, items) => {
      const el = $(sel);
      el.innerHTML = (items || [])
        .map((it) => {
          const val = it.value ?? "";
          const label = state.uiLang === "hi" ? (it.label_hi || it.label_en) : (it.label_en || it.label_hi);
          return `<option value="${esc(val)}">${esc(label || val)}</option>`;
        })
        .join("");
    };
    fill("#bld-subject", opts.subjects || []);
    fill("#bld-verb", opts.verbs || []);
    fill("#bld-obj", opts.objects || []);
    fill("#bld-tense", opts.tenses || []);
    if ($("#bld-obj").options.length > 1) $("#bld-obj").selectedIndex = 1;
  } catch (err) {
    console.warn("Builder options failed:", err);
  }

  $("#btn-bld-run").addEventListener("click", async () => {
    const payload = {
      subject: $("#bld-subject").value,
      subject_gender: $("#bld-gender").value,
      verb: $("#bld-verb").value,
      obj: $("#bld-obj").value || null,
      tense: $("#bld-tense").value,
      polarity: $("#bld-polarity").value,
      is_question: $("#bld-question").checked,
    };
    try {
      const res = await api("/api/grammar/builder/build", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      const renderSlots = (slots) =>
        (slots || [])
          .map(
            (s) => `
            <span class="slot-chip">
              <span class="role">${esc(s.role)}</span>
              <span class="val">${esc(s.text)}</span>
              ${s.roman ? `<span class="muted small">${esc(s.roman)}</span>` : ""}
            </span>`
          )
          .join("");

      $("#bld-result").innerHTML = `
        <div class="stack">
          <div class="output-box">
            <span class="badge badge-accent">Hindi (SOV Order)</span>
            <div class="big-script mt-sm">${esc(res.hindi_devanagari)}</div>
            <div class="roman-line">${esc(res.hindi_roman)}</div>
            <div class="pill-row mt-sm">${renderSlots(res.hindi_slots)}</div>
            <div class="chip-row mt-sm">${(res.hindi_applied_laws || []).map((l) => `<span class="badge">${esc(l)}</span>`).join("")}</div>
          </div>
          <div class="output-box">
            <span class="badge badge-ok">English (SVO Order)</span>
            <div class="big-script mt-sm">${esc(res.english_text)}</div>
            <div class="pill-row mt-sm">${renderSlots(res.english_slots)}</div>
            <div class="chip-row mt-sm">${(res.english_applied_laws || []).map((l) => `<span class="badge">${esc(l)}</span>`).join("")}</div>
          </div>
        </div>`;
    } catch (err) {
      $("#bld-result").innerHTML = `<p class="badge badge-err">${esc(err.message)}</p>`;
    }
  });
}

// ── 5. Phonetic Typing Lab ────────────────────────────────────────────────

function setupTypingLab() {
  let timer = null;
  const runToDev = async (text) => {
    if (!text.trim()) {
      $("#type-dev-out").textContent = "—";
      $("#type-syllables").innerHTML = "";
      return;
    }
    const res = await api("/api/transliterate", {
      method: "POST",
      body: JSON.stringify({ text, direction: "to_devanagari" }),
    });
    $("#type-dev-out").textContent = res.devanagari;
    $("#type-syllables").innerHTML = (res.syllables || [])
      .map(
        (s) => `
        <div class="syllable-pill">
          <span class="dev">${esc(s.devanagari)}</span>
          <span class="rom">${esc(s.roman)}</span>
        </div>`
      )
      .join("");
  };

  $("#type-roman").addEventListener("input", (e) => {
    clearTimeout(timer);
    timer = setTimeout(() => runToDev(e.target.value), 120);
  });

  $$("[data-type-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("#type-roman").value = btn.dataset.typeSample;
      runToDev(btn.dataset.typeSample);
    });
  });

  $("#btn-copy-dev").addEventListener("click", () => {
    navigator.clipboard?.writeText($("#type-dev-out").textContent || "");
    $("#btn-copy-dev").textContent = "Copied!";
    setTimeout(() => ($("#btn-copy-dev").textContent = "Copy"), 1200);
  });

  let revTimer = null;
  $("#type-dev-in").addEventListener("input", (e) => {
    clearTimeout(revTimer);
    const val = e.target.value;
    revTimer = setTimeout(async () => {
      if (!val.trim()) {
        $("#type-roman-out").textContent = "—";
        return;
      }
      const res = await api("/api/transliterate", {
        method: "POST",
        body: JSON.stringify({ text: val, direction: "to_roman" }),
      });
      $("#type-roman-out").textContent = res.roman;
    }, 120);
  });
}

// ── 6. Offline Bilingual Chat (Same-Device + 1-Use AES-256-GCM E2EE) ─────

async function deriveAesKey(passphrase, roomId) {
  const enc = new TextEncoder();
  const baseKey = await crypto.subtle.importKey("raw", enc.encode(passphrase), "PBKDF2", false, ["deriveKey"]);
  return crypto.subtle.deriveKey(
    { name: "PBKDF2", salt: enc.encode(`lingualaw-v1:${roomId}`), iterations: 120000, hash: "SHA-256" },
    baseKey,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"]
  );
}

function bytesToB64(bytes) {
  return btoa(String.fromCharCode(...bytes));
}
function b64ToBytes(b64) {
  return Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
}

async function encryptPayload(cryptoKey, obj) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const data = new TextEncoder().encode(JSON.stringify(obj));
  const ct = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, cryptoKey, data);
  return { iv: bytesToB64(iv), ciphertext: bytesToB64(new Uint8Array(ct)) };
}

async function decryptPayload(cryptoKey, ivB64, ctB64) {
  const iv = b64ToBytes(ivB64);
  const ct = b64ToBytes(ctB64);
  const pt = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, cryptoKey, ct);
  return JSON.parse(new TextDecoder().decode(pt));
}

function appendBubble(threadEl, whoClass, speakerLabel, original, translated, roman) {
  const div = document.createElement("div");
  div.className = `chat-bubble ${whoClass}`;
  div.innerHTML = `
    <div class="muted small">${esc(speakerLabel)}</div>
    <div class="big-script" style="font-size:1.25rem">${esc(translated)}</div>
    ${roman ? `<div class="roman-line">${esc(roman)}</div>` : ""}
    <div class="muted small mt-sm">Original: ${esc(original)}</div>
  `;
  threadEl.appendChild(div);
  threadEl.scrollTop = threadEl.scrollHeight;
}

function setupChat() {
  $("#btn-chat-mode-same").addEventListener("click", () => {
    $("#chat-same-device").hidden = false;
    $("#chat-e2ee").hidden = true;
    $("#btn-chat-mode-same").classList.add("btn-primary");
    $("#btn-chat-mode-e2ee").classList.remove("btn-primary");
  });

  $("#btn-chat-mode-e2ee").addEventListener("click", () => {
    $("#chat-same-device").hidden = true;
    $("#chat-e2ee").hidden = false;
    $("#btn-chat-mode-e2ee").classList.add("btn-primary");
    $("#btn-chat-mode-same").classList.remove("btn-primary");
  });

  // Same-Device Chat
  $("#btn-same-flip").addEventListener("click", () => {
    $("#same-pane-a").classList.toggle("flipped");
  });
  $("#btn-same-clear").addEventListener("click", () => {
    $("#same-thread").innerHTML = "";
  });

  const handleSameSend = async (sender, inputEl, srcSel, tgtSel) => {
    const text = inputEl.value.trim();
    if (!text) return;
    inputEl.value = "";
    const src = $(srcSel).value;
    const tgt = $(tgtSel).value;
    const res = await api("/api/translate", {
      method: "POST",
      body: JSON.stringify({ text, source_lang: src, target_lang: tgt }),
    });
    appendBubble(
      $("#same-thread"),
      sender === "A" ? "from-a" : "from-b",
      `Person ${sender} (${src.toUpperCase()} → ${tgt.toUpperCase()})`,
      res.normalized_source || text,
      res.translated_text,
      res.romanization
    );
  };

  $("#same-form-a").addEventListener("submit", (e) => {
    e.preventDefault();
    handleSameSend("A", $("#same-input-a"), "#same-lang-a", "#same-lang-b");
  });
  $("#same-form-b").addEventListener("submit", (e) => {
    e.preventDefault();
    handleSameSend("B", $("#same-input-b"), "#same-lang-b", "#same-lang-a");
  });

  // One-Time-Key E2EE Chat
  async function connectE2ee(roomId, keyStr, role, myLang) {
    if (!window.crypto?.subtle) {
      alert("WebCrypto requires localhost or HTTPS.");
      return;
    }
    const cryptoKey = await deriveAesKey(keyStr.toUpperCase(), roomId);
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const wsUrl = `${proto}://${location.host}/ws/chat/${encodeURIComponent(roomId)}?key=${encodeURIComponent(keyStr)}&role=${encodeURIComponent(role)}&lang=${encodeURIComponent(myLang)}`;
    const ws = new WebSocket(wsUrl);

    state.e2ee = { ws, roomId, keyStr, cryptoKey, role, myLang };
    $("#e2ee-room-area").hidden = false;
    $("#e2ee-thread").innerHTML = "";
    $("#e2ee-status").textContent = "Connecting (AES-256-GCM)...";

    ws.onmessage = async (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.type === "connected") {
        $("#e2ee-status").textContent = msg.peer_present
          ? `Connected as ${role.toUpperCase()} — Peer Online (AES-256-GCM)`
          : `Connected as ${role.toUpperCase()} — Waiting for partner...`;
      } else if (msg.type === "peer_joined") {
        $("#e2ee-status").textContent = `Partner joined (${msg.lang.toUpperCase()}) — 1-Use Key Now Locked!`;
      } else if (msg.type === "peer_left") {
        $("#e2ee-status").textContent = "Partner disconnected. Session ended.";
      } else if (msg.type === "cipher_message") {
        try {
          const plain = await decryptPayload(cryptoKey, msg.iv, msg.ciphertext);
          const tr = await api("/api/translate", {
            method: "POST",
            body: JSON.stringify({
              text: plain.text,
              source_lang: msg.sender_lang,
              target_lang: myLang,
            }),
          });
          appendBubble(
            $("#e2ee-thread"),
            "from-a",
            `Partner (${msg.sender_lang.toUpperCase()} → ${myLang.toUpperCase()} • E2EE)`,
            plain.text,
            tr.translated_text,
            tr.romanization
          );
        } catch (err) {
          appendBubble($("#e2ee-thread"), "from-a", "Decryption Error", "", String(err), "");
        }
      }
    };

    ws.onclose = (ev) => {
      $("#e2ee-status").textContent = `Disconnected (${ev.reason || "closed"})`;
    };
  }

  $("#btn-e2ee-create").addEventListener("click", async () => {
    const hostLang = $("#e2ee-host-lang").value;
    const room = await api("/api/chat/rooms", {
      method: "POST",
      body: JSON.stringify({ host_lang: hostLang }),
    });
    $("#e2ee-created-info").hidden = false;
    $("#e2ee-share-code").textContent = room.share_code;
    $("#e2ee-lan-url").textContent = `Local Wi-Fi / Hotspot URL: http://${room.lan_ip}:${location.port || 8765}`;
    await connectE2ee(room.room_id, room.one_time_key, "host", hostLang);
  });

  $("#btn-e2ee-join").addEventListener("click", async () => {
    const raw = $("#e2ee-join-code").value.trim();
    if (!raw.includes(":")) {
      alert("Paste the full code in ROOMID:XXXX-XXXX-XXXX-XXXX format.");
      return;
    }
    const [roomId, keyStr] = raw.split(":", 2);
    await connectE2ee(roomId.trim().toUpperCase(), keyStr.trim().toUpperCase(), "guest", $("#e2ee-guest-lang").value);
  });

  $("#e2ee-send-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = $("#e2ee-msg-input").value.trim();
    if (!text || !state.e2ee.ws || state.e2ee.ws.readyState !== WebSocket.OPEN) return;
    $("#e2ee-msg-input").value = "";
    const env = await encryptPayload(state.e2ee.cryptoKey, { text });
    state.e2ee.ws.send(
      JSON.stringify({
        sender_lang: state.e2ee.myLang,
        iv: env.iv,
        ciphertext: env.ciphertext,
        ts: Date.now(),
      })
    );
    appendBubble($("#e2ee-thread"), "from-b", `You (${state.e2ee.myLang.toUpperCase()} • E2EE)`, text, text, "");
  });

  $("#btn-e2ee-leave").addEventListener("click", async () => {
    if (state.e2ee.ws) state.e2ee.ws.close();
    if (state.e2ee.roomId) {
      await api(`/api/chat/rooms/${state.e2ee.roomId}`, { method: "DELETE" }).catch(() => {});
    }
    $("#e2ee-room-area").hidden = true;
    $("#e2ee-created-info").hidden = true;
  });
}

// ── Boot ──────────────────────────────────────────────────────────────────

async function init() {
  setupControls();
  setupDictionaryAndTranslator();
  setupLaws();
  setupSentenceEngine();
  setupTypingLab();
  setupChat();

  await loadUiLanguage(state.uiLang);
  await loadCourse();
  await loadLaws();

  try {
    const health = await api("/api/health");
    const total = health.dictionary?.total_entries ?? 0;
    const pairs = (health.translation_pairs || []).map((p) => `${p.from}→${p.to}`).join(", ") || "dictionary fallback";
    $("#dict-stats-line").textContent = `${total.toLocaleString()} indexed entries • Offline NMT pairs: ${pairs}`;
  } catch {}
}

init();
