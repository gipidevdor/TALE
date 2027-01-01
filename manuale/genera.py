# SPDX-License-Identifier: Apache-2.0
"""Compone il manuale in HTML statico. Ogni cartella numerata è un’edizione."""
from html import escape
from itertools import chain
import json
from pathlib import Path
import re
import shutil
import os
import unicodedata
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from latex2mathml.converter import convert
from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import BashLexer
from pygments.lexer import RegexLexer, words
from pygments.token import Comment, Keyword, Name, Number, Operator, Text

BASE = Path(__file__).resolve().parent
USCITA = BASE.parent / "build" / "manuale"
TEMA = BASE / "tema"
ambiente = Environment(loader=FileSystemLoader(TEMA), autoescape=select_autoescape(),
                       undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)


class Tale(RegexLexer):
    tokens = {"root": [
        (r"//[^\n]*", Comment),
        (words("pubblica funzione restituisce richiede garantisce dimostra se altrimenti "
               "sia risultato e o implica non caso esamina variante struttura usa predicato "
               "costante diminuisce ripeti volte da applica per ogni in calcola osserva "
               "modifica scrivi sposta scansione mentre conserva passo valore stato".split(),
               prefix=r"\b", suffix=r"\b"), Keyword),
        (r"\b(Intero|Logico|Sequenza|Vista|vero|falso)\b", Name.Builtin),
        (r"\d+", Number.Integer),
        (r"[^\W\d]\w*(?=\()", Name.Function),
        (r"\w+", Text),
        (r"[+*=<>!-]+", Operator),
        (r"\s+|.", Text),
    ]}


def evidenzia(testo, lingua, attributi):
    lettore = {"tale": Tale, "sh": BashLexer, "bash": BashLexer}.get(lingua)
    if lettore:
        return highlight(testo, lettore(), HtmlFormatter(nowrap=True))
    return escape(testo)


def formula(testo, opzioni):
    """Componi le derivazioni in MathML prima della pubblicazione."""
    blocco = opzioni["display_mode"]
    # Il convertitore allinea le colonne di array, ma ignora quelle di aligned.
    if r"\begin{aligned}" in testo:
        colonne = max(riga.count("&") for riga in testo.split(r"\\")) + 1
        schema = ("rl" * colonne)[:colonne]
        testo = testo.replace(r"\begin{aligned}", r"\begin{array}{" + schema + "}")
        testo = testo.replace(r"\end{aligned}", r"\end{array}")
    esito = convert(testo, display="block" if blocco else "inline")
    if "\\" in esito:
        raise ValueError(f"Comando matematico non composto: {testo}")
    return esito


markdown = MarkdownIt("commonmark", {"highlight": evidenzia, "html": False}).enable("table")
markdown.use(dollarmath_plugin, renderer=formula, allow_labels=False)
blocco_originale = markdown.renderer.rules["fence"]


def esempio(blocchi, indice, opzioni, ambiente):
    """Mostra al lettore la stessa diagnosi che il controllo richiede a talec."""
    forma = blocchi[indice].info.strip()
    codice = blocco_originale(blocchi, indice, opzioni, ambiente)
    if forma == "tale" and ambiente.get("edizione") == "0.1.0":
        nota = "Sorgente per talec"
        if re.search(r"\bIntero\b", blocchi[indice].content):
            nota += " · Intero nella firma corrisponde a Intero64 nella specifica"
        return f'<figure class="esempio">{codice}<figcaption class="sorgente">{nota}</figcaption></figure>\n'
    if forma == "tale frammento":
        nota = "Frammento da inserire nel programma"
    elif forma.startswith("tale rifiuta: "):
        attesa = escape(forma.removeprefix("tale rifiuta: "))
        nota = f"Rifiuto atteso · «{attesa}»"
    else:
        return codice
    return f'<figure class="esempio">{codice}<figcaption>{nota}</figcaption></figure>\n'


markdown.renderer.rules["fence"] = esempio


def ancora(titolo):
    testo = unicodedata.normalize("NFC", titolo.lower())
    return re.sub(r"[^\w]+", "-", testo).strip("-")


def capitolo(edizione, nome, numero, parte):
    sorgente = BASE / edizione / (nome + ".md")
    testo = sorgente.read_text(encoding="utf-8")
    testo = testo.removeprefix("<!-- SPDX-License-Identifier: Apache-2.0 -->")
    doc = BeautifulSoup(markdown.render(testo, {"edizione": edizione}), "html.parser")
    titolo = doc.h1.extract().get_text()
    sezioni = []
    usati = set()
    for voce in doc.select("h2, h3"):
        testo = voce.get_text()
        chiave = ancora(testo)
        if chiave in usati:
            raise ValueError(f"{sorgente}: titolo ripetuto {testo}")
        usati.add(chiave)
        voce["id"] = chiave
        if voce.name == "h2":
            sezioni.append((chiave, testo))
    for link in doc.select("a[href], img[src]"):
        chiave = "href" if link.name == "a" else "src"
        url = urlsplit(link[chiave])
        if url.scheme or url.netloc:
            continue
        if url.path.startswith("../../"):
            risorsa = (sorgente.parent / unquote(url.path)).resolve()
            percorso = risorsa.relative_to(BASE.parent.resolve())
            if not risorsa.exists():
                raise ValueError(f"{sorgente}: file mancante {percorso}")
            if chiave == "src":
                # Il capitolo sul marchio usa gli stessi originali del tema.
                if percorso.parent != Path("docs/identita") or risorsa.suffix != ".svg":
                    raise ValueError(f"{sorgente}: immagine del marchio inattesa {percorso}")
                link[chiave] = "../../tema/" + risorsa.name
                continue
            azione = "tree" if risorsa.is_dir() else "blob"
            base = ambiente.globals["repository"]
            link[chiave] = f"{base}/{azione}/main/{link[chiave][6:]}"
        elif url.path.endswith(".md"):
            if "/" in url.path:
                raise ValueError(f"{sorgente}: rimando esterno all’edizione {url.path}")
            link["href"] = "../" + url.path[:-3] + "/" + ("#" + url.fragment if url.fragment else "")
    for tabella in doc.select("table"):
        tabella.wrap(doc.new_tag("div", attrs={"class": "tabella", "tabindex": "0"}))
    return dict(nome=nome, titolo=titolo, numero=f"{numero:02}", parte=parte,
                url=f"{edizione}/{nome}/", corpo=str(doc), sezioni=sezioni)


def scrivi(url, modello, **dati):
    destinazione = USCITA / url
    destinazione.mkdir(parents=True, exist_ok=True)
    radice = "../" * url.count("/") or "./"
    html = ambiente.get_template(modello).render(radice=radice, **dati)
    (destinazione / "index.html").write_text(html, encoding="utf-8")


def controlla():
    pagine = {}
    riferimenti = []
    for pagina in USCITA.rglob("*.html"):
        dom = BeautifulSoup(pagina.read_text(encoding="utf-8"), "html.parser")
        pagine[pagina] = {n["id"] for n in dom.select("[id]")}
        for nodo in dom.select("a[href], img[src], script[src], link[href]"):
            url = urlsplit(nodo.get("href") or nodo["src"])
            if not url.scheme:
                file = (pagina.parent / unquote(url.path)).resolve() if url.path else pagina
                riferimenti.append((pagina, file / "index.html" if file.is_dir() else file, url.fragment))
    for origine, file, frammento in riferimenti:
        if not file.is_relative_to(USCITA) or not file.is_file() or (
                frammento and unquote(frammento) not in pagine.get(file, set())):
            raise ValueError(f"{origine}: riferimento mancante {file}#{frammento}")
    print(f"{len(pagine)} pagine, {len(riferimenti)} rimandi interni verificati.")


def genera():
    ambiente.globals["repository"] = "https://github.com/" + os.environ.get(
        "GITHUB_REPOSITORY", "gipidevdor/TALE")
    edizioni = {}
    for codice in json.loads((BASE / "edizioni.json").read_text()):
        if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:[.](?:0|[1-9][0-9]*)){2}", codice) or codice in edizioni:
            raise ValueError(f"Edizione non valida o ripetuta: {codice}")
        dati = json.loads((BASE / codice / "indice.json").read_text(encoding="utf-8"))
        capitoli = []
        for parte, nomi in dati["parti"].items():
            for nome in nomi:
                capitoli.append(capitolo(codice, nome, len(capitoli) + 1, parte))
        previsti = {p.stem for p in (BASE / codice).glob("*.md")}
        elencati = {c["nome"] for c in capitoli}
        if len(elencati) != len(capitoli) or elencati != previsti:
            raise ValueError(f"Controlla i capitoli di {codice}: {elencati ^ previsti}")
        edizioni[codice] = dict(titolo=dati["titolo"], capitoli=capitoli, codice=codice)
    ultima = next(reversed(edizioni))
    if USCITA.exists():
        shutil.rmtree(USCITA)
    shutil.copytree(TEMA / "font", USCITA / "tema/font")
    for file in chain(TEMA.glob("*.css"), TEMA.glob("*.js"), TEMA.glob("*.webp"),
                      (BASE.parent / "docs/identita").glob("*.svg")):
        shutil.copy(file, USCITA / "tema")
    (USCITA / ".nojekyll").touch()
    for nome in ("LICENSE", "NOTICE"):
        shutil.copy(BASE.parent / nome, USCITA / (nome + ".txt"))
    for codice, ed in edizioni.items():
        dati = dict(ed=ed, edizioni=edizioni, ultima=ultima)
        prefisso = codice + "/"
        scrivi(prefisso, "copertina.html", **dati)
        if codice == ultima:
            scrivi("", "copertina.html", **dati)
            scrivi("edizioni/", "edizioni.html", **dati)
        ricerca = []
        rimandi_indice = []
        for i, cap in enumerate(ed["capitoli"]):
            scrivi(cap["url"], "capitolo.html", cap=cap, posizione=i, **dati)
            for sezione in re.split(r"(?=<h2 )", cap["corpo"]):
                blocco = BeautifulSoup(sezione, "html.parser")
                voce = blocco.h2
                id_sezione = "#" + voce["id"] if voce else ""
                for espressione in blocco.select("math"):
                    espressione.replace_with(espressione.get_text())
                # Una ricerca per simbolo porta alla regola della riga dell’indice.
                if cap["nome"] == "indice":
                    for riga in blocco.select("tbody tr"):
                        termini = riga.select("td:first-child code")
                        regola = riga.select_one("td a[href]")
                        if termini and regola:
                            url = urljoin(cap["url"], regola["href"])
                            rimandi_indice.append([url, cap["titolo"], riga.td.get_text(),
                                                   riga.get_text(" ", strip=True)])
                ricerca.append([cap["url"] + id_sezione, cap["titolo"],
                                voce.get_text() if voce else "", blocco.get_text(" ", strip=True)])
        (USCITA / prefisso / "ricerca.json").write_text(
            json.dumps(rimandi_indice + ricerca, ensure_ascii=False), encoding="utf-8")
        # Entrambi i prefissi storici identificano la stessa specifica.
        if codice == "0.1.0":
            for alias in ("01", "2026"):
                shutil.copytree(USCITA / codice, USCITA / alias)
    controlla()


if __name__ == "__main__":
    genera()
