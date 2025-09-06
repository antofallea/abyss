"use strict";

class Dive {
  constructor(data) {
    this.data = data;
    this.question = 0;
    this.limit = data.budget;
    this.steps = ["-".repeat(data.probes.length)];
    this.cursor = 0;
    this.focus = null;
  }

  get key() { return this.steps[this.cursor]; }
  get result() { return this.data.states[this.key][this.question]; }
  get spent() {
    return this.data.probes.reduce((sum, p, i) => sum + (this.key[i] === "-" ? 0 : p.cost), 0);
  }
  get remaining() { return Math.max(this.limit - this.spent, 0); }
  get over() { return this.result.next === "ask" && this.result.worst > this.remaining; }
  get active() {
    return this.data.worlds.map(w => [...this.key].every((v, i) => v === "-" || v === w.probes[i]));
  }

  edit(index, value) {
    if (!Number.isInteger(index) || index < 0 || index >= this.key.length ||
        !["0", "1", "-"].includes(value)) throw new Error("Invalid observation");
    const next = this.key.slice(0, index) + value + this.key.slice(index + 1);
    if (this.key === next) return;
    this.steps.splice(this.cursor + 1, Infinity, next);
    this.seek(this.cursor + 1);
  }

  seek(i) {
    this.cursor = Math.max(0, Math.min(i, this.steps.length - 1));
    this.focus = null;
  }

  reset() {
    this.steps = [this.steps[0]];
    this.limit = this.data.budget;
    this.seek(0);
  }

  snapshot() {
    const d = this.data;
    const readings = d.probes.flatMap((p, i) => this.key[i] === "-" ? [] :
      [{probe: p.id, answer: this.key[i] === "1"}]);
    return {model: d.model, question: d.questions[this.question].id,
      budget: this.limit, observations: readings};
  }
}

if (typeof module !== "undefined") module.exports = Dive;
