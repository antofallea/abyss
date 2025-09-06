const assert = require("node:assert/strict");
const Dive = require("../abyss/ui/session.js");
const data = {model: "case", questions: [{id: "q"}], budget: 3,
  probes: [{id: "x", cost: 1}, {id: "y", cost: 2}],
  states: {"--": [{next:"ask", worst:3}], "1-": [{next:"ask", worst:2}]},
  worlds: [{probes: "10"}, {probes: "00"}]};
const d = new Dive(data);
assert.equal(d.over, false);
d.limit = 2;
d.edit(0, "1");
assert.deepEqual(d.active, [true, false]);
assert.equal(d.over, true);
assert.equal(d.snapshot().observations[0].answer, true);
d.edit(1, "0");
assert.equal(d.spent, 3);
d.seek(1);
d.edit(0, "0");
assert.equal(d.steps.length, 3);
assert.equal(d.key, "0-");
d.reset();
assert.equal(d.limit, 3);
assert.equal(d.spent, 0);
assert.throws(() => d.edit(3, "0"));
console.log("Dive controls passed");
