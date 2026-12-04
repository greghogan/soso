const assert = require("node:assert/strict");
const test = require("node:test");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

test("offline form wiring, practice cases, and result announcements", () => {
  const html = fs.readFileSync(path.join(__dirname, "runtime", "run-score.html"), "utf8");
  const source = fs.readFileSync(path.join(__dirname, "runtime", "run-score.js"), "utf8");
  assert.match(html, /<script src="run-score\.js" defer>/);
  assert.match(html, /id="messages" role="status"/);
  const element = () => ({
    listeners: new Map(), value: "", checked: false, disabled: false, textContent: "",
    addEventListener(name, fn) { this.listeners.set(name, fn); },
    dispatch(name) { this.listeners.get(name)?.({preventDefault() {}}); }
  });
  const nodes = new Map(Array.from(html.matchAll(/id="([^"]+)"/g), m => [m[1], element()]));
  const fields = new Map(Array.from(html.matchAll(/<((?:input|select)) name="([^"]+)"([^>]*)>/g),
    ([_, tag, name, attrs]) => [name, {...element(), type: /type="checkbox"/.test(attrs) ? "checkbox" : tag}]));
  // Some controls put type before name.
  for (const [_, name] of html.matchAll(/<input type="checkbox" name="([^"]+)"/g))
    fields.set(name, {...element(), type: "checkbox"});
  const form = nodes.get("run-score");
  form.elements = {namedItem: n => fields.get(n)};
  const examples = [...html.matchAll(/data-example="([^"]+)"/g)].map(m => ({...element(), dataset: {example: m[1]}}));
  vm.runInNewContext(source, {document: {getElementById: k => nodes.get(k), querySelectorAll: () => examples}});
  const get = id => nodes.get(id);
  get("plan-mm").valueAsNumber = 2092;
  get("drop-mm").valueAsNumber = 84;
  get("route-time").dispatch("submit");
  assert.match(get("path-time").textContent, /7.0 cm.*3.5 cm.*3.9 s/);
  get("route-time").dispatch("input");
  assert.equal(get("path-time").textContent, "");
  const choose = id => examples.find(ex => ex.dataset.example === id).dispatch("click");
  const submit = () => form.dispatch("submit");
  const score = key => get("score-" + key).textContent;
  assert.equal(get("result").hidden, true);
  choose("finish"); assert.equal(fields.get("elapsed").value, "");
  submit(); assert.match(get("messages").textContent, /elapsed time/);
  fields.get("elapsed").value = "46.12"; submit();
  assert.equal(score("time"), "220");
  assert.equal(get("messages").textContent, "Raw run score: 234 points.");
  choose("retry"); assert.equal(fields.get("loopHeight").disabled, true);
  submit(); assert.equal(score("loop"), "0"); assert.equal(score("total"), "289");
  choose("timeout"); assert.equal(fields.get("elapsed").disabled, true);
  assert.equal(fields.get("loopHeight").disabled, false);
  submit(); assert.equal(score("total"), "118");
  assert.match(get("reason-time").textContent, /90 s without a full crossing/);
  get("clear-example").dispatch("click");
  assert.equal(fields.get("elapsed").disabled, false);
  assert.equal(get("result").hidden, true);
});
