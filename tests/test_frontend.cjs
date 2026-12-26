// Synthetic DOM/fetch simulation. No actual browser or model is exercised.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

class Element {
  constructor(tag = "DIV", value = "") {
    this.tagName = tag; this.value = value; this.options = []; this.children = [];
    this.disabled = false; this.hidden = false; this.checked = false; this.textContent = "";
    this.events = {}; this.classList = {toggle(){}, add(){}, remove(){}};
  }
  addEventListener(event, fn) { (this.events[event] ||= []).push(fn); }
  async trigger(event) { for (const fn of this.events[event] || []) await fn(); }
  replaceChildren(...items) { this.children = items; this.options = items; this.value = items[0]?.value || ""; }
  add(option) { this.options.push(option); if (this.options.length === 1) this.value = option.value; }
  append(el) { this.children.push(el); }
  focus() {}
  select() {}
  click() {}
}
class Option { constructor(text, value) { this.textContent = text; this.value = value; } }
const html = fs.readFileSync(path.join(__dirname,"../web/index.html"),"utf8");
const ids = [...html.matchAll(/id="([^"]+)"/g)].map(match => match[1]);
const elements = Object.fromEntries(ids.map(id => [id, new Element()]));
for (const id of ["original", "result", "sources", "instructions"]) elements[id].tagName = "TEXTAREA";
for (const id of ["model", "mode", "scope", "context"]) elements[id].tagName = "SELECT";
Object.assign(elements.mode,{value:"GENERAL"}); Object.assign(elements.scope,{value:"light"}); Object.assign(elements.context,{value:"32768"});
const $ = id => { if (!elements[id]) throw new Error("Missing DOM ID "+id); return elements[id]; };
const requests = [];
let nextData = null;
const fetch = async (resource, options) => {
  requests.push([resource,options]);
  if (resource === "/api/models") return {ok:true,json:async()=>({models:[{name:"fake:3b",size:2e9}]})};
  if (resource === "/api/rewrite") return {ok:true,json:async()=>nextData};
  throw new Error("Unexpected fetch");
};
async function main() {
  const context = vm.createContext({document:{getElementById:$,createElement:()=>new Element()}, fetch, Option,
      confirm:()=>true, navigator:{clipboard:{writeText:async()=>{}}}, Blob, URL, setTimeout});
  vm.runInContext(fs.readFileSync(path.join(__dirname,"../web/app.js"),"utf8"),context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal($("model").value,"fake:3b");
  assert.equal($("connection-text").textContent,"Ollama connected");
  assert.equal($("run").disabled,true);
  await $("sample").trigger("click");
  assert.match($("original").value,/recovery targets/);
  assert.equal($("run").disabled,true);
  $("local-confirm").checked=true;
  await $("local-confirm").trigger("change");
  assert.equal($("run").disabled,false);
  const input = $("original").value;
  nextData={status:"edited",text:"Edited sample.",note:"Example editorial note.",output_words:2,elapsed_seconds:1,model:"fake:3b",warnings:["Model self-review"]};
  await $("run").trigger("click");
  assert.equal($("result").value,"Edited sample.");
  assert.equal($("note").textContent,"Example editorial note.");
  assert.equal($("copy").disabled,false);
  const sent = JSON.parse(requests.at(-1)[1].body);
  assert.equal(sent.text,input); assert.equal(sent.local_only_confirmed,true);
  $("mode").value="AUDIT"; await $("mode").trigger("change");
  assert.equal($("scope").disabled,true);
  assert.equal($("result").value,"");
  nextData={status:"audit",text:input,note:"Audit findings.",output_words:50,elapsed_seconds:1,model:"fake:3b",warnings:[]};
  await $("run").trigger("click");
  assert.equal($("result").value,input);
  assert.equal($("result-status").textContent,"Audit only");
  console.log("Synthetic frontend workflow passed: connect, sample, confirmation, edit, audit, notes and result controls.");
}
main().catch(err=>{console.error(err);process.exitCode=1;});
