"use strict";

const $ = id => document.getElementById(id);
const pad = n => String(n).padStart(2, "0");
const yn = value => value === "1" ? "Sì" : "No";
const polar = (r, a) => [315 + Math.cos(a) * r, 190 + Math.sin(a) * r];

function shape(node, tag, attrs, text) {
  const part = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k,v] of Object.entries(attrs)) part.setAttribute(k, v);
  if (text !== undefined) part.textContent = text;
  node.append(part);
  return part;
}

function background() {
  const dial = $("dial");
  const terrain = $("terrain");
  for (const side of [-1, 1]) {
    for (let i=0; i<17; i++) {
      const curve = [];
      for (let y=-10; y<=390; y+=3) {
        const t = y / 38 + side * .9 + i * .063;
        const x = 299 - i * 7.5 + 28 * Math.sin(t) + 10 * Math.sin(2.4*t + side)
                    + 7 * Math.cos(5.3*t + .4*i);
        curve.push((y===-10 ? "M" : "L") + (315+side*x).toFixed(1) + " " + y);
      }
      shape(terrain, "path", {d:curve.join(" "), stroke:"#2c7184", "stroke-width":.9,
        opacity:.14 + .14 * Math.cos(i * .36) ** 2, fill:"none"});
    }
  }
  for (const r of [43,86,129,173,184]) {
    shape(dial, "circle", {cx:315,cy:190,r,stroke:"#397080","stroke-width":.9,
      "stroke-dasharray":r===129?"3 5":"none", opacity:r===184?.9:.6,fill:"none"});
  }
  for (let i=0; i<120; i++) {
    const a = i * Math.PI / 60;
    const [x1,y1] = polar(i%5 ? 180 : 174,a);
    const [x2,y2] = polar(184,a);
    shape(dial, "line", {x1,y1,x2,y2,stroke:"#5897a4",opacity:i%5?.4:.9});
    if (i%15===0) {
      shape(dial, "line", {x1:315,y1:190,x2,y2,stroke:"#397080",opacity:.54,"stroke-dasharray":"2 5"});
    }
  }
  shape(dial, "path", {d:"M306 190h18 M315 181v18",stroke:"#73dcca","stroke-width":1.6});
  for (const [x,y,text] of [[37,42,"N  0°"],[549,42,"090°"],[37,344,"270°"],[549,344,"S 180°"]]) {
    shape(dial,"text",{x,y},text);
  }
}

function drawWorlds(dive) {
  const points = $("points");
  points.replaceChildren();
  const active = dive.active;
  const n = active.length;
  const tiny = n > 24;
  dive.data.worlds.forEach((world,i) => {
    const positive = world.answers[dive.question] === "1";
    const color = positive ? "#6dedcf" : "#ff9878";
    const selected = dive.focus === i;
    const r = tiny ? 168 * Math.sqrt((i+.5)/n) : n<=6 ? 105 : i%3===0 ? 75 : 141;
    const angle = tiny ? i * 2.399963 : (i*2*Math.PI/n - 1.17);
    const [x,y] = polar(r,angle);
    const label = "S" + pad(i+1);
    const g = shape(points,"g",{
      class:"point" + (active[i] ? "" : " off") + (selected ? " selected" : ""),
      transform:"translate("+x+" "+y+")",tabindex:active[i]?0:-1,role:"button",
      "aria-disabled":String(!active[i]),"aria-pressed":String(selected),
      "aria-label":"Scenario "+(i+1)+", risposta "+(positive?"sì":"no")
    });
    const radius = tiny ? 3.2 : 6;
    shape(g,"circle",{r:radius*3,fill:"transparent"});
    shape(g,"circle",{r:radius*2.35,fill:color,class:"halo"});
    if (positive) shape(g,"circle",{r:radius,fill:color});
    else shape(g,"rect",{x:-radius*.8,y:-radius*.8,width:radius*1.6,height:radius*1.6,
      rx:1.5,fill:color,transform:"rotate(45)"});
    if (selected) shape(g,"circle",{r:radius*2.8,stroke:color,fill:"none"});
    if (!tiny) shape(g,"text",{x:0,y:26,"text-anchor":"middle"},label);
    if (!active[i]) return;
    function inspect(keyboard) {
      dive.focus = selected ? null : i;
      drawWorlds(dive);
      if (keyboard) points.children[i].focus();
    }
    g.onclick = () => inspect(false);
    g.onkeydown = e => {
      if (["Enter"," "].includes(e.key)) { e.preventDefault(); inspect(true); }
    };
  });
  const detail = $("detail");
  const w = dive.data.worlds[dive.focus];
  $("empty").hidden = active.some(Boolean);
  if (w && active[dive.focus]) {
    detail.textContent = "S" + pad(dive.focus+1) + "   /   " +
      dive.data.atoms.map((name,i) => name + " · " + yn(w.bits[i])).join("   /   ");
  } else {
    detail.textContent = active.some(Boolean) ?
      "Seleziona un punto per leggere le ipotesi di quello scenario. I punti spenti sono esclusi." :
      "Rimuovi una delle letture incompatibili indicate nell’analisi per riesaminare questo caso.";
  }
}
