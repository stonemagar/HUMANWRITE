"use strict";
const $ = id => document.getElementById(id);
const original = $("original"), result = $("result"), model = $("model");
const mode = $("mode"), scope = $("scope"), run = $("run");
const copy = $("copy"), download = $("download"), localConfirm = $("local-confirm");
const feedback = $("feedback"), note = $("note"), warnings = $("warnings");
let localReady = false, loadingModels = false, busy = false, lastResult = null;
const sample = "The recovery targets for the proposed cloud service are one hour for the customer database and four hours for the complete order service. These targets have not been verified through recovery testing. The project team will decide whether to adopt the service after reviewing the test evidence. The purpose of the review is to assess whether the configuration meets the retailer's business requirements.";
function wordCount(value) { return value.trim() ? value.trim().split(/\s+/u).length : 0; }
function counts() { $("original-count").textContent = wordCount(original.value) + " words · " + original.value.length.toLocaleString() + " characters"; }
function message(text, error = false) { feedback.textContent = text; feedback.classList.toggle("error", error); }
function setEnabled() {
  run.disabled = busy || loadingModels || !localReady || !localConfirm.checked || !model.value || !original.value.trim();
  $("refresh").disabled = busy || loadingModels;
  for (const el of [model, mode, scope, $("context"), original, $("sources"), $("instructions"), $("clear"), $("sample"), localConfirm]) {
    el.disabled = busy || (el === model && (!localReady || loadingModels)) || (el === scope && mode.value === "AUDIT");
  }
  $("run-label").textContent = busy ? "Processing…" : mode.value === "AUDIT" ? "Audit draft" : "Refine draft";
  $("arrow").textContent = busy ? "…" : "→";
}
function connection(status, text) { $("connection").className = "connection " + status; $("connection-text").textContent = text; }
async function api(path, options = {}) {
  const response = await fetch(path, {cache: "no-store", ...options});
  let data;
  try { data = await response.json(); } catch { throw new Error("Invalid response from the local app. Restart it and try again."); }
  if (!response.ok) throw new Error(data.error || "Local request failed.");
  return data;
}
async function refreshModels() {
  if (busy || loadingModels) return;
  loadingModels = true;
  const selected = model.value;
  connection("", "Checking Ollama…"); message("Checking installed local models…");
  localReady = false; setEnabled();
  model.replaceChildren(new Option("Checking models…", ""));
  try {
    const data = await api("/api/models");
    model.replaceChildren();
    if (!data.models.length) {
      model.add(new Option("No local GGUF models", ""));
      connection("offline", "No local model");
      $("model-help").textContent = "Download a local text model in Ollama.";
      $("setup").open = true;
      message("Install a local model, then refresh.");
    } else {
      for (const item of data.models) {
        const size = (item.size / 1e9).toFixed(1);
        const label = item.name + " · " + size + " GB";
        model.add(new Option(label, item.name));
      }
      if ([...model.options].some(option => option.value === selected)) model.value = selected;
      localReady = true;
      $("model-help").textContent = "Only downloaded local GGUF models are listed.";
      connection("connected", "Ollama connected");
      message("Choose a draft and confirm local-only mode.");
    }
  } catch (err) {
    model.replaceChildren(new Option("Ollama unavailable", ""));
    connection("offline", "Ollama offline");
    $("model-help").textContent = "Open Ollama and refresh.";
    $("setup").open = true;
    message(err.message, true);
  } finally { loadingModels = false; setEnabled(); }
}
function clearResult() {
  lastResult = null; result.value = ""; result.hidden = true; $("empty").hidden = false;
  $("result-count").textContent = "0 words"; $("result-status").textContent = "No result";
  copy.disabled = true; download.disabled = true; note.textContent = "Material edits, evidence limitations and audit findings will appear here separately.";
  note.classList.add("muted"); $("note-badge").hidden = true; warnings.hidden = true; warnings.replaceChildren();
}
function updateMode() {
  const audit = mode.value === "AUDIT";
  $("output-heading").textContent = audit ? "Original (unchanged)" : "Refined draft";
  $("output-subheading").textContent = audit ? "Audit findings appear in the note" : "Model output";
  setEnabled();
}
function showResult(data) {
  lastResult = data;
  result.value = data.text; result.hidden = false; $("empty").hidden = true;
  $("result-count").textContent = data.output_words + " words";
  const labels = {edited:"Edited", unchanged:"Unchanged", audit:"Audit only", hold:"Verification hold"};
  $("result-status").textContent = labels[data.status] || data.status;
  $("note").textContent = data.note; note.classList.remove("muted"); $("note-badge").hidden = false;
  warnings.replaceChildren(); const ul = document.createElement("ul");
  for (const warning of data.warnings || []) { const li = document.createElement("li"); li.textContent = warning; ul.append(li); }
  warnings.append(ul); warnings.hidden = false;
  copy.disabled = false; download.disabled = false;
  message((labels[data.status] || "Completed") + " · " + data.elapsed_seconds + "s · " + data.model + " · Review before use.");
}
async function performEdit() {
  if (run.disabled) return;
  clearResult(); busy = true; setEnabled();
  message("Ollama is processing the complete protocol and draft. Larger context may take several minutes.");
  try {
    const data = await api("/api/rewrite", {
      method: "POST", headers: {"Content-Type":"application/json", "X-Humanwrite-Request":"1"},
      body: JSON.stringify({model:model.value, mode:mode.value, scope:scope.value, text:original.value,
        sources:$("sources").value, instructions:$("instructions").value, context:Number($("context").value), local_only_confirmed:localConfirm.checked})
    });
    showResult(data);
  } catch (err) { message(err.message, true); } finally { busy = false; setEnabled(); }
}
original.addEventListener("input", () => { counts(); if (lastResult) { clearResult(); message("Draft changed. Refine again to generate a new result."); } setEnabled(); });
$("sample").addEventListener("click", () => { if (original.value.trim() && !confirm("Replace the current draft with a synthetic sample?")) return; original.value = sample; counts(); clearResult(); setEnabled(); });
$("clear").addEventListener("click", () => { if (original.value.trim() && !confirm("Clear the current draft and result?")) return; original.value = ""; counts(); clearResult(); setEnabled(); });
scope.addEventListener("change", () => {
  $("scope-help").textContent = {light:"Minimum necessary edits. Retain suitable phrasing.", natural:"Improve rhythm and readability where useful.", structure:"Reorganise the argument without adding claims."}[scope.value];
});
mode.addEventListener("change", () => { clearResult(); updateMode(); });
for (const el of [model, scope, $("context"), $("sources"), $("instructions")]) {
  el.addEventListener(el.tagName === "TEXTAREA" ? "input" : "change", () => { if (lastResult) { clearResult(); message("Editing settings changed. Run again for a new result."); } setEnabled(); });
}
localConfirm.addEventListener("change", setEnabled);
$("refresh").addEventListener("click", refreshModels); run.addEventListener("click", performEdit);
copy.addEventListener("click", async () => {
  if (!lastResult) return;
  try { await navigator.clipboard.writeText(result.value); message("Draft copied."); } catch { result.focus(); result.select(); message("Select and copy the draft manually."); }
});
download.addEventListener("click", () => {
  if (!lastResult) return;
  const blob = new Blob([result.value], {type:"text/plain;charset=utf-8"});
  const url = URL.createObjectURL(blob); const anchor = document.createElement("a");
  anchor.href = url; anchor.download = "humanwrite-draft.txt"; anchor.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
});
counts(); updateMode(); refreshModels();
