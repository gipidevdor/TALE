<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

<p align="center">
  <img src="docs/assets/tale-hero.svg" alt="TALE — italiano tecnico normato" width="100%">
</p>

<p align="center">
  <a href="https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml"><img src="https://github.com/gpicchiarelli/TALE/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  &nbsp;
  <a href="LICENSE"><img src="https://img.shields.io/badge/licenza-BSD--3--Clause-0b3d91?style=flat" alt="Licenza BSD-3-Clause"></a>
</p>

# TALE

TALE è un progetto di linguaggio di programmazione nativo che assume
l’**italiano tecnico normato** come parte della propria architettura, non come
semplice traduzione superficiale di parole chiave inglesi. Il disegno mira a un
linguaggio compilato, staticamente tipizzato e sicuro rispetto alla memoria,
con una catena di strumenti controllabile dal progetto e priva di dipendenze
obbligatorie da LLVM, Clang o GCC.

La prima piattaforma è Apple Silicon con formato eseguibile Mach-O. Il cammino
architetturale previsto è:

```text
TALE → TALE-0 → RI → AArch64 → TALO → Mach-O
```

Questa è la direzione del prodotto completo. Il deposito contiene già una
catena di avvio funzionante, una macchina Seed, strumenti scritti in TALE-Seed
e un primo compilatore `talec` su un profilo deliberatamente ristretto. Non
contiene ancora l’intero linguaggio descritto dal documento fondativo. La
distinzione tra **visione**, **norma accettata**, **attuazione** ed **evidenza**
è essenziale per leggere correttamente il progetto.

## Stato in breve

| Piano | Stato effettivo |
| --- | --- |
| Identità e principi | Definiti dalla [PNT-0001](docs/normativa/proposte/PNT-0001-documento-fondativo.md), Accettata / Fondativa |
| Processo normativo | Operativo tramite PNT, [indice ufficiale](docs/normativa/INDICE.md) e controllo `talenorma` |
| Formati minimi | TALO, AArch64 e Mach-O definiti e verificati nel profilo del primo traguardo |
| Avvio della catena | TALE-Seed, seedbc, macchina Seed e abbassamento Seed presenti |
| `taleas` e `taleld` | Presenti in TALE-Seed per il profilo dimostrato; non sono ancora strumenti generali |
| `talec` | Presente in TALE-Seed; riconosce il profilo aritmetico consolidato F2–F3km |
| Prodotto TALE completo | Non ancora raggiunto: restano aperte parti del linguaggio, TALE-0 completo, RI e autocompilazione |

Il risultato più forte oggi riproducibile è la catena che parte da un piccolo
programma TALE, ne calcola il valore, genera AArch64 o TALO, costruisce un
Mach-O e termina il processo con codice di uscita `42`. È un traguardo reale e
verificato, ma circoscritto: non va confuso con un compilatore di uso generale.

La spiegazione estesa e aggiornata è in
[`docs/progetto/STATO.md`](docs/progetto/STATO.md). Il profilo F2–F3km è
descritto in prosa in
[`docs/linguaggio/profilo-aritmetico.md`](docs/linguaggio/profilo-aritmetico.md).

## Come orientarsi

| Se vuoi capire… | Parti da… |
| --- | --- |
| che cosa vuole essere TALE | [`docs/progetto/README.md`](docs/progetto/README.md) |
| che cosa esiste davvero oggi | [`docs/progetto/STATO.md`](docs/progetto/STATO.md) |
| come sono disposti i componenti | [`docs/progetto/ARCHITETTURA.md`](docs/progetto/ARCHITETTURA.md) |
| quale linguaggio accetta oggi `talec` | [`docs/linguaggio/README.md`](docs/linguaggio/README.md) |
| quali decisioni sono vincolanti | [`NORMATIVA.md`](NORMATIVA.md) e [`docs/normativa/INDICE.md`](docs/normativa/INDICE.md) |
| come contribuire | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| come deve operare un agente | [`AGENTS.md`](AGENTS.md) |

## Struttura del deposito

| Percorso | Responsabilità |
| --- | --- |
| [`docs/progetto/`](docs/progetto/README.md) | Visione leggibile, architettura e stato del prodotto |
| [`docs/linguaggio/`](docs/linguaggio/README.md) | Guide informative al linguaggio e ai profili attuati |
| [`docs/normativa/`](docs/normativa/README.md) | Processo PNT, indice ufficiale, proposte e vettori normativi |
| [`src/bootstrap/`](src/bootstrap/LEGGIMI.md) | Nuclei macchina e specifiche della catena di avvio |
| [`src/seed/`](src/seed/LEGGIMI.md) | Sorgenti ufficiali in TALE-Seed e relativi artefatti seedbc |
| [`strumenti/`](strumenti/) | Oracoli, generatori e controlli di sviluppo; non sono il prodotto TALE |
| [`prove/`](prove/README.md) | Politica e materiali di prova |
| [`docs/agentic/`](docs/agentic/README.md) | Metodo operativo per agenti e automazioni |

La disposizione segue una regola semplice: la norma dice **che cosa deve
valere**; i sorgenti realizzano quella norma; le prove producono evidenze; le
guide spiegano il sistema senza acquisire autorità normativa.

## Verifiche locali

```bash
make docs-check
make agent-check
make verifica-onda-f-host
```

Le prove che eseguono direttamente binari Mach-O richiedono macOS su Apple
Silicon. Gli oracoli scritti in Python sono strumenti di confronto e diagnosi:
non sostituiscono `talec`, `taleas`, `taleld` o la macchina Seed ufficiale.

## Governo del progetto

Le decisioni osservabili su sintassi, semantica, tipi, formati e catena degli
strumenti passano attraverso le **Proposte Normative TALE (PNT)**. Solo una PNT
indicata come **Accettata** nell’indice ufficiale è vincolante nel proprio
ambito; una Bozza resta un’ipotesi, anche quando descrive una direzione
ragionevole o possiede già un prototipo.

Il corpo del documento fondativo non viene duplicato nelle guide. In caso di
contrasto, prevalgono la PNT-0001 e le PNT Accettate secondo le regole del
processo normativo.

## Licenza

TALE è distribuito con licenza [BSD 3-Clause](LICENSE), identificatore SPDX
`BSD-3-Clause`.
