"use strict";

const dives = JSON.parse($("models").textContent).map(d => new Dive(d));
let dive = dives[0];
const credits = n => n + (n===1 ? " credito" : " crediti");

function tag(parent, type, text, cls="") {
  const part = document.createElement(type);
  if (text !== null) part.textContent = text;
  if (cls) part.className = cls;
  parent.append(part);
  return part;
}

function button(parent, text, cls, action) {
  const b = tag(parent,"button",text,cls);
  b.type = "button";
  b.onclick = action;
  return b;
}

function mission(index) {
  dive = dives[index];
  $("caseNo").textContent = "Caso " + pad(index+1);
  [...$("missions").children].forEach((el,i) => el.setAttribute("aria-pressed",i===index));
  $("question").replaceChildren();
  dive.data.questions.forEach((q,i) => {
    const opt = tag($("question"),"option",q.title);
    opt.value = i;
  });
  $("question").value = dive.question;
  $("context").textContent = dive.data.context;
  $("limit").max = Math.max(1,dive.data.budget,dive.data.probes.reduce((a,p)=>a+p.cost,0));
  $("limit").value = dive.limit;
  $("hint").hidden = true;
  $("how").setAttribute("aria-expanded","false");
  render();
}

function advice() {
  const el = $("advice");
  el.replaceChildren();
  const r = dive.result;
  if (r.next === "ask" && !dive.over) {
    const p = dive.data.probes[r.probe];
    tag(el,"span",credits(p.cost),"cost");
    tag(el,"div","Prossima verifica","tag");
    tag(el,"h3",p.prompt);
    const buttons = tag(el,"div",null,"decide");
    for (const bit of ["1","0"]) {
      button(buttons,yn(bit),"",() => {
        dive.edit(r.probe,bit);
        render();
        $("advice").setAttribute("tabindex","-1");
        $("advice").focus({preventScroll:true});
      });
    }
  } else {
    tag(el,"div","Esito del piano","tag");
    const messages = {
      over:["Budget insufficiente","Per garantire una risposta servono ancora " + credits(r.worst) + ". Aumenta il limite o simula una lettura."],
      true:["Risposta certa · Sì","Tutti gli scenari compatibili confermano la risposta."],
      false:["Risposta certa · No","Tutti gli scenari compatibili escludono questa ipotesi."],
      conflict:["Letture incompatibili","Controlla le prove in conflitto indicate qui sotto."],
      unobservable:["Manca una verifica","Due scenari danno esiti identici per ogni test disponibile e risposte opposte alla domanda."]
    };
    const [title,subtitle] = messages[dive.over?"over":r.next];
    tag(el,"h3",title);
    tag(el,"p",subtitle);
  }
}

function controls() {
  $("balance").textContent = credits(dive.remaining) + (dive.remaining===1?" residuo":" residui");
  const extra = dive.spent > dive.limit ? " · fuori budget" :
    (dive.result.next==="ask" ? " · piano ≤ " + dive.result.worst : "");
  $("expense").textContent = "Costo " + dive.spent + " su " + dive.limit + extra;
  $("limit").setAttribute("aria-valuetext",credits(dive.limit));
  advice();
  const list = $("probes");
  list.replaceChildren();
  const log = [];
  dive.data.probes.forEach((p,i) => {
    const row = tag(list,"div",null,"row");
    const name = tag(row,"span",p.name);
    name.title = p.prompt;
    tag(row,"span",p.cost+" cr","cost");
    const set = tag(row,"div",null,"choices");
    for (const bit of ["1","0"]) {
      const active = dive.key[i] === bit;
      const b = button(set,yn(bit),bit==="1"?"yes":"no",() => {
        dive.edit(i,active?"-":bit);
        render();
        $(b.id).focus({preventScroll:true});
      });
      b.id = "p-"+i+"-"+bit;
      b.title = p.prompt;
      b.setAttribute("aria-label",p.prompt+" "+yn(bit));
      b.setAttribute("aria-pressed",active);
    }
    if (dive.key[i] !== "-") log.push(p.name+" · "+yn(dive.key[i]));
  });
  $("log").textContent = log.join("   /   ") || "Nessuna osservazione attiva";
  $("back").disabled = dive.cursor===0;
  $("forward").disabled = dive.cursor===dive.steps.length-1;
}

function describe(label) {
  if (label.startsWith("@")) {
    const i = dive.data.probes.findIndex(p=>p.id===label.slice(1));
    return dive.data.probes[i].name + " · " + yn(dive.key[i]);
  }
  return dive.data.rules[label];
}

function analysis() {
  const r = dive.result;
  const panel = $("table");
  panel.replaceChildren();
  if (r.status !== "split") {
    const bad = r.status==="conflict";
    $("comparison").textContent = bad ? "Quali prove si contraddicono?" : "Perché la risposta è certa?";
    $("why").textContent = bad ?
      "Queste condizioni insieme rendono impossibile ogni scenario. Togliendone una, il gruppo indicato torna coerente." :
      "Queste condizioni bastano per stabilire la risposta. Ciascuna è necessaria in questa spiegazione.";
    const list = tag(panel,"ul",null);
    if (!r.core.length) tag(list,"li","Basta la forma logica della domanda.");
    for (const label of r.core) tag(list,"li",describe(label));
    return;
  }
  const [a,b] = r.pair.map(i=>dive.data.worlds[i]);
  const count = [...a.bits].filter((bit,i)=>bit!==b.bits[i]).length;
  $("comparison").textContent = r.next==="unobservable" ? "Indistinguibili per i sensori" :
    count===1 ? "Una sola differenza" : count + " differenze minime";
  $("why").textContent = r.next==="unobservable" ?
    "Nessuna delle verifiche disponibili separa questi due scenari. Serve un altro tipo di misura." :
    "Tra tutte le coppie che danno risposte opposte, queste due differiscono per il minor numero di ipotesi.";
  const table = tag(panel,"table",null);
  const head = tag(tag(table,"thead",null),"tr",null);
  tag(head,"th","Ipotesi");
  r.pair.forEach((id,i)=>tag(head,"th","S"+pad(id+1)+" · "+(i?"No":"Sì"),i?"no":"yes"));
  const body = tag(table,"tbody",null);
  dive.data.atoms.forEach((name,i) => {
    const tr = tag(body,"tr",null,a.bits[i]===b.bits[i]?"":"diff");
    tag(tr,"td",name);
    tag(tr,"td",yn(a.bits[i]));
    tag(tr,"td",yn(b.bits[i]));
  });
}

function render() {
  const r = dive.result;
  $("title").textContent = dive.data.questions[dive.question].title;
  $("status").dataset.state = r.status;
  $("status").textContent = {true:"Certo · Sì",false:"Certo · No",split:"In sospeso",conflict:"Conflitto"}[r.status];
  $("count").replaceChildren();
  tag($("count"),"b",r.yes+r.no);
  tag($("count"),"span","/ "+dive.data.worlds.length);
  $("legend").replaceChildren();
  for (const key of ["yes","no"]) {
    const line = tag($("legend"),"div",key==="yes"?"Sì":"No","legendRow "+key);
    tag(line,"strong",r[key]);
  }
  drawWorlds(dive);
  controls();
  analysis();
}

dives.forEach((d,i) => {
  const b = button($("missions"),null,"",()=>mission(i));
  tag(b,"small",pad(i+1));
  tag(b,"span",d.data.title);
});
$("question").onchange = e => {dive.question = Number(e.target.value);dive.focus=null;render();};
$("limit").oninput = e => {dive.limit=Number(e.target.value);controls();};
$("how").onclick = () => {
  $("hint").hidden = !$("hint").hidden;
  $("how").setAttribute("aria-expanded",String(!$("hint").hidden));
};
$("back").onclick = () => {dive.seek(dive.cursor-1);render();};
$("forward").onclick = () => {dive.seek(dive.cursor+1);render();};
$("clear").onclick = () => {dive.reset();$("limit").value=dive.limit;render();};
$("save").onclick = () => {
  const data = JSON.stringify(dive.snapshot(),null,2);
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([data],{type:"application/json"}));
  link.download = "abyss-" + dive.data.model.slice(0,8) + ".json";
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
background();
mission(0);
