<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Rationale estetico TALE — dal hero a tutto l’artwork

Questo documento spiega **perché** l’identità visiva di TALE è fatta così.
Non è marketing: è la stessa logica di **esplicitezza, norma e tracciabilità**
applicata alla superficie grafica. Fonte di verità formale del linguaggio:
[PNT-0001](../normativa/proposte/PNT-0001-documento-fondativo.md). Inventario
file: [`LEGGIMI.md`](LEGGIMI.md).

## 1. Il hero come origine

Il canone grafico nasce da **`tale-hero`** (1600×900): una sola composizione
tipografica a piena lastra. Ogni altra lastra (`og`, `square`, `banner`,
`mark`) è una **variante di formato** dello stesso manifesto — non un redesign.

| Principio TALE (prodotto) | Traduzione visiva sul hero |
| --- | --- |
| Italiano tecnico normato | Wordmark serif da frontespizio / norma stampata, non UI tech |
| Il punto termina il periodo (§49) | `TALE` + punto; il punto blu è l’unico accento cromatico |
| Lessico chiuso, niente sinonimi | Copy fisso; niente slogan rotanti |
| Assenza di comportamento nascosto | Nessuna decorazione, gradiente, icona, illustrazione |
| Determinismo | Layout simmetrico, filetti a spessore fisso, posizioni dichiarate |
| Tracciabilità | Gerarchia a tre livelli leggibile come «titolo → tesi → motto» |

Il hero **non** è un paesaggio né un prodotto in uso: è un **frontespizio**.
TALE è prima di tutto un atto normativo sul linguaggio; l’immagine deve
sembrare carta e inchiostro, non dashboard.

## 2. Semantica degli elementi (hero)

```text
        ─────────────          filetto superiore (contenimento)
              TALE.            wordmark + punto (periodo)
        ─────────────          filetto inferiore
   italiano tecnico · …        tesi: identità tecnica
      periodo · punto · norma  motto: grammatica → regola
```

### 2.1 Fondo `#f4ebd8`

Crema carta, non bianco schermo e non dark mode. Evoca:

* pagina stampata / bozza normativa;
* calore dell’italiano scritto, non del terminal.

Non è «soft tech»: è **supporto cartaceo**. Il contrasto con l’inchiostro
scuro sostituisce ombre e glow.

### 2.2 Inchiostro `#1a1510`

Quasi-nero caldo (non `#000` puro). Legge come inchiostro tipografico,
allineato a documenti e PNT, non a neon su OLED.

### 2.3 Accento `#0b3d91` — solo il punto

Un solo pixel semantico: il **punto** dopo TALE.

* Grammatica: il punto chiude il periodo (decisione già approvata).
* Identità: «TALE.» non è un logo astratto; è una **frase completata**.
* Blu istituzionale (non viola AI, non ciano cyber): autorità + legame
  implicito con piattaforme Apple / documentazione tecnica sobria.

Regola dura: **nessun altro elemento** del manifesto usa l’accento, salvo
ripetizione del medesimo punto nel wordmark.

### 2.4 Filetti

Due linee orizzontali a `stroke-width` 1.5, `stroke-linecap="square"`,
simmetriche rispetto al wordmark. Sono il «corpo» tipografico del titolo
(come in un manifesto o in un frontespizio classico): delimitano senza
ornare. Cap square = spigolo esplicito, niente morbidezza da pill UI.

### 2.5 Tipografia Georgia / Times

Serif di testo lungo, non display fantasia:

* peso culturale dell’italiano scritto e della norma;
* rifiuto di Inter / Roboto / system UI come voce del brand;
* raster macOS: Georgia; Linux: Liberation / DejaVu (vedi LEGGIMI).

Tracking ampio sul wordmark (`letter-spacing` ~0.12em): solennità e
leggibilità a distanza; non «startup stretch».

### 2.6 Tagline primaria

`italiano tecnico normato · compilato · tipizzato · sicuro nella memoria`

Quattro attributi **ortogonali** dell’identità (lingua → compilazione → tipi
→ memoria). Separati da interpunto medio (`·`), non da virgole pubblicitarie:
è un elenco normativo, non uno slogan.

### 2.7 Motto secondario

`periodo · punto · norma`

Catena minima della grammatica ufficiale → segno tipografico → governo PNT.
È il riassunto estetico del progetto: dalla frase alla regola.

Colore `#5c5346`: gerarchia inferiore, stesso inchiostro «invecchiato»,
non grigio freddo da UI secondaria.

## 3. Composizione: una sola scena

Il primo viewport (README, hero) deve leggere come **una** composizione:

* brand a livello hero (wordmark dominante);
* una tesi;
* un motto;
* zero card, badge, chip, stats, collage, overlay.

Allineato alla regola di prodotto: se togliessi la parola TALE, resterebbe
chiaro che si tratta di un **linguaggio / norma**, non di un SaaS generico.

## 4. Dal hero al bundle

| Lastra | Ruolo | Come eredita il hero |
| --- | --- | --- |
| `tale-hero` | README, manifesto primario | Canone completo |
| `tale-og` | Anteprima social / Open Graph | Stesso manifesto, crop 1200×630 |
| `tale-square` | Avatar, lastra 1:1 | Stesso asse centrale, margini adattati |
| `tale-banner` | Fascia orizzontale | Wordmark più compatto in altezza |
| `tale-mark` | Icona / marchio 512 | Wordmark + filetti + motto; tagline lunga omessa o ridotta |

**Vietato** per varianti:

* dark mode «per coerenza social»;
* seconda palette;
* icona geometrica alternativa al wordmark;
* illustrazioni di chip, alberi AST, robot, bandiere.

Una sola voce tipografica; cambia solo il **formato**.

## 5. Cosa l’estetica rifiuta (di proposito)

| Tentazione comune | Perché no per TALE |
| --- | --- |
| Viola / indigo gradient AI | Identità da LLM generico, non da norma italiana |
| Dark + glow + neon | Estetica «runtime / VM»; TALE non ha ambiente obbligatorio |
| Logo astratto / monogramma criptico | Lessico chiuso: il nome deve leggersi |
| Screenshot di codice come hero | Il prodotto è la **lingua e la norma**, non un IDE |
| Illustrazioni narrative | Rischio di metafora non tracciabile; il manifesto è già la tesi |
| Card, badge, pill cluster | Rumore; contraddice assenza di zucchero |

## 6. Coerenza con la catena (oltre il marketing)

L’artwork non sostituisce le PNT, ma **rima** con esse:

* come TALO è indipendente da Mach-O, il manifesto è indipendente da mode UI;
* come il catalogo A64 è fonte unica, il hero è fonte unica dello stile;
* come O0 deve restare corretto, esiste un «O0 grafico»: solo tipografia,
  nessuna ottimizzazione decorative.

Ownership e freeze: `docs/agentic/coordinamento-onde.md` (path
`docs/assets/tale-hero.*` e bundle correlato).

## 7. Criteri di accettazione per nuove superfici

Prima di aggiungere o cambiare artwork TALE, verificare:

1. **Deriva dal hero?** Stessa palette, stesso wordmark `TALE.` con punto blu,
   stessi filetti, stesso copy (o sottoinsieme esplicito).
2. **Una composizione?** Niente dashboard nel primo piano.
3. **Serif istituzionale?** Niente stack system come voce primaria del brand.
4. **Accento unico?** Solo il punto (o ripetizione del wordmark completo).
5. **Tracciabile?** Motivazione in questo rationale o in changelog; no
   «mi piaceva così».
6. **Nessuna contraddizione con PNT-0001** su italiano tecnico, esplicitezza,
   assenza di comportamento nascosto.

Se un requisito di piattaforma (es. favicon monocromatica) impone riduzione:
ridurre **fedelmente** (wordmark o punto), non inventare un secondo simbolo.

## 8. Sintesi in una frase

> L’estetica TALE è un **frontespizio tipografico**: carta crema, inchiostro
> caldo, un solo punto blu che chiude il periodo — perché il linguaggio è
> norma scritta in italiano, non un’interfaccia da ottimizzare.

## Riferimenti

- Asset: [`LEGGIMI.md`](LEGGIMI.md), `tale-hero.svg`, bundle correlato
- README: hero in testa al deposito
- PNT-0001 §3 (principi), §49 (punto / periodo)
- Coordinamento: [`../agentic/coordinamento-onde.md`](../agentic/coordinamento-onde.md)
- Raster: `strumenti/rasterizza-hero.py`
