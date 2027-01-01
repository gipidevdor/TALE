// SPDX-License-Identifier: Apache-2.0
const {base, edizione} = document.body.dataset;
const finestra = document.querySelector("dialog");
const campo = finestra.querySelector("input");
const risultati = document.querySelector("#risultati");
const normalizza = s => s.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
let indice;

async function cerca() {
  finestra.showModal();
  campo.select();
  if (!indice) {
    risultati.textContent = "Caricamento…";
    try {
      const dati = await fetch(base + edizione + "/ricerca.json");
      indice = await dati.json();
    } catch {
      risultati.textContent = "Impossibile caricare la ricerca. Riprova o consulta l’indice.";
      return;
    }
  }
  filtra();
}

function filtra() {
  if (!indice) return;
  const richiesta = normalizza(campo.value.trim());
  const parole = richiesta.split(/\s+/).filter(Boolean);
  risultati.replaceChildren();
  if (!parole.length) {
    risultati.textContent = "Cerca una parola o un’espressione in questa edizione.";
    return;
  }
  const voci = [];
  for (const [url, capitolo, titolo, testo] of indice) {
    const nome = normalizza(titolo || capitolo);
    const corpo = normalizza(testo);
    if (!parole.every(p => nome.includes(p) || corpo.includes(p))) continue;
    const esatta = nome === richiesta || nome.split(", ").includes(richiesta);
    const peso = esatta ? parole.length + 1 : parole.filter(p => nome.includes(p)).length;
    const inizio = Math.max(0, corpo.indexOf(parole[0]) - 45);
    const link = document.createElement("a");
    link.href = base + url;
    link.textContent = capitolo + (titolo ? " · " + titolo : "");
    const estratto = document.createElement("small");
    estratto.textContent = (inizio ? "…" : "") + testo.slice(inizio, inizio + 145) + "…";
    link.append(estratto);
    voci.push({peso, link});
  }
  voci.sort((a, b) => b.peso - a.peso);
  for (const voce of voci) risultati.append(voce.link);
  if (!voci.length) risultati.textContent = "Nessun risultato in questa edizione. Prova con una sola parola.";
}

campo.addEventListener("input", filtra);
campo.addEventListener("keydown", evento => {
  if (evento.key === "Enter") {
    evento.preventDefault();
    risultati.querySelector("a")?.click();
  }
});
risultati.addEventListener("click", () => finestra.close());
finestra.addEventListener("click", evento => {
  if (evento.target === finestra) finestra.close();
});
document.querySelector("#cerca").onclick = cerca;
document.addEventListener("keydown", evento => {
  if (evento.key === "/" && !finestra.open && !evento.metaKey && !evento.ctrlKey) {
    evento.preventDefault();
    cerca();
  }
});

const menu = document.querySelector("aside details");
if (menu) {
  const compatto = matchMedia("(max-width:820px)");
  const adatta = () => { menu.open = !compatto.matches; };
  adatta();
  compatto.addEventListener("change", adatta);
  const attivo = menu.querySelector("[aria-current]");
  if (menu.open && attivo.offsetTop > menu.parentNode.clientHeight) {
    menu.parentNode.scrollTop = attivo.offsetTop - 140;
  }
}

const sezioni = [...document.querySelectorAll("article h2, article h3")];
for (const titolo of sezioni) {
  const ancora = document.createElement("a");
  ancora.href = "#" + titolo.id;
  ancora.append(...titolo.childNodes);
  titolo.append(ancora);
}
const voci = document.querySelectorAll(".sezioni a:not(.stampa)");
function posizione() {
  const attiva = [...document.querySelectorAll("article h2")].filter(h => h.getBoundingClientRect().top <= 130).pop();
  for (const voce of voci) {
    if (attiva && decodeURIComponent(voce.hash) === "#" + attiva.id) voce.setAttribute("aria-current", "location");
    else voce.removeAttribute("aria-current");
  }
}
if (voci.length) {
  document.addEventListener("scroll", posizione, {passive:true});
  posizione();
}

if (navigator.clipboard) {
  for (const codice of document.querySelectorAll("pre code")) {
    const copia = document.createElement("button");
    copia.textContent = "Copia";
    copia.onclick = async () => {
      try {
        await navigator.clipboard.writeText(codice.textContent);
        copia.textContent = "Copiato";
      } catch {
        copia.textContent = "Seleziona e copia il testo";
      }
      setTimeout(() => { copia.textContent = "Copia"; }, 1600);
    };
    codice.before(copia);
  }
}
