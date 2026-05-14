// Exercise the actual embedded scripts without a browser or a package download.
// This minimal DOM checks behavior. CSS layout still requires visual testing.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const page = fs.readFileSync("demo/index.html", "utf8");
const nodes = new Map();
class Element {
  constructor() { this.children = []; this.attrs = {}; this.dataset = {}; }
  set id(v) { this.name = v; nodes.set(v, this); }
  get id() { return this.name; }
  setAttribute(k,v) { this.attrs[k] = String(v); }
  append(c) { this.children.push(c); }
  replaceChildren(...cs) { this.children = cs; }
  focus() {}
  click() { if (this.onclick && !this.disabled) this.onclick(); }
}
const get = id => nodes.get(id);
for (const [,id] of page.matchAll(/\bid="([^"]+)"/g)) new Element().id = id;
const [model, ...scripts] = [...page.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
get("models").textContent = model;
let download;
const document = {getElementById:get, createElement:()=>new Element(),
                  createElementNS:()=>new Element()};
const ctx = vm.createContext({document, Blob, setTimeout:()=>{},
  URL:{createObjectURL:blob=>{download=blob;return "blob:test";}}});
for (const script of scripts) vm.runInContext(script,ctx);
const click = id => get(id).click();
const answer = i => get("advice").children.at(-1).children[i].click();
const status = () => get("status").dataset.state;
const mission = i => get("missions").children[i].click();
assert.equal(get("points").children.length, 12);
assert.equal(status(),"split");
get("points").children[0].click();
assert.match(get("detail").textContent,/^S01/);
get("limit").oninput({target:{value:"2"}});
assert.equal(get("advice").children[1].textContent,"Budget insufficiente");
click("clear");
answer(1);
assert.match(get("advice").children[2].textContent,/NOX/);
answer(0);
assert.equal(status(),"true");
assert.equal(get("count").children[0].textContent,2);
click("save");
click("back");
assert.equal(status(),"split");
click("forward");
assert.equal(status(),"true");
click("p-1-1");
assert.equal(status(),"conflict");
click("p-1-1");
assert.equal(status(),"true");
mission(1);
get("question").onchange({target:{value:"1"}});
assert.equal(get("advice").children[1].textContent,"Manca una verifica");
mission(2);
click("p-0-0");
assert.equal(status(),"false");
mission(0);
assert.equal(status(),"true");
download.text().then(text => {
  const snapshot = JSON.parse(text);
  assert.equal(snapshot.observations.length,2);
  assert.equal(snapshot.observations[0].answer,false);
  console.log(text);
}).catch(e=>{ console.error(e); process.exitCode = 1; });
