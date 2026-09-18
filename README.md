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
  <a href="https://github.com/gpicchiarelli/TALE/actions/workflows/codeql.yml"><img src="https://github.com/gpicchiarelli/TALE/actions/workflows/codeql.yml/badge.svg" alt="CodeQL"></a>
  &nbsp;
  <a href="docs/normativa/INDICE.md"><img src="https://img.shields.io/badge/normativa-PNT-0b3d91?style=flat" alt="Normativa PNT"></a>
  &nbsp;
  <img src="https://img.shields.io/badge/piattaforma-macOS%20Apple%20Silicon-0b3d91?style=flat" alt="Piattaforma macOS Apple Silicon">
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
| Processo normativo | Operativo: PNT, [indice ufficiale](docs/normativa/INDICE.md) e controllo `talenorma` |
| Formati minimi | TALO, AArch64 e Mach-O definiti e verificati nel profilo del primo traguardo |
| Avvio della catena | TALE-Seed, seedbc, macchina Seed e abbassamento Seed presenti |
| `taleas` e `taleld` | Presenti in TALE-Seed per il profilo dimostrato; non ancora strumenti generali |
| `talec` — canone | Profilo aritmetico F2–F3km, nucleo di controllo, moduli e RIM1: PNT Accettate fino alla PNT-0358 |
| `talec` — comando unificato | Candidato, PNT-0412…0479 in **Bozza**: da uno a quattro file `.tale` a Mach-O con un solo comando e nessun selettore di profilo |
| Prodotto TALE completo | Non ancora raggiunto: restano aperte parti del linguaggio, TALE-0 completo, RI e autocompilazione |

Il risultato più forte oggi riproducibile parte da uno a quattro file `.tale` e
produce un Mach-O eseguibile attraverso stadi Seed, senza analisi nell’ambiente
ospite. Il comando comune copre procedure intere, legami locali immutabili,
selezione, iterazione finita, coppie e vettori compatti, possesso e prestiti
immutabili, verificatori con risultati strutturati e moduli compilati
separatamente (TALI, TALO e TALP v2). Le classi già attuate possiedono una
prova nativa con uscita `42`; una variante osservabile termina con `43`. Errori
di sorgente, RIM1 o RIG1 producono diagnostiche strutturate e posizionate.

È un traguardo reale e verificato, ma circoscritto: le PNT-0359…0479 sono
Bozze e non descrivono un compilatore generale. Il dettaglio, componente per
componente, è in [`docs/progetto/STATO.md`](docs/progetto/STATO.md); il profilo
F2–F3km è descritto in prosa in
[`docs/linguaggio/profilo-aritmetico.md`](docs/linguaggio/profilo-aritmetico.md).

## Provalo

Servono macOS su Apple Silicon e Python 3: gli eseguibili Mach-O prodotti sono
firmati ad hoc ed eseguiti direttamente.

```bash
make compila SORGENTE=docs/normativa/vettori/funzioni/somma-42.tale USCITA=build/somma
./build/somma; echo $?   # 42
```

Due unità sorgente (una libreria e un programma principale) attraversano
compilazioni separate e un pacchetto di oggetti:

```bash
python3 strumenti/talec.py \
  docs/normativa/vettori/moduli/libreria.tale \
  docs/normativa/vettori/moduli/principale.tale \
  -o build/moduli
./build/moduli; echo $?   # 42
```

Non esiste un’opzione `PROFILO`: il coordinatore ospitante trasporta soltanto i
byte, invoca la macchina Seed e firma l’uscita; riconoscimento, lessico,
sintassi, tipi, RI e generazione restano negli stadi Seed. Le varianti
numeriche sopravvivono temporaneamente nel formato RIM1 per compatibilità, non
nell’interfaccia del compilatore.

<details>
<summary>Altri esempi, fino a quattro unità sorgente</summary>

```bash
make compila SORGENTE=docs/normativa/vettori/ri-minima/controllo.tale USCITA=build/controllo
./build/controllo

make compila SORGENTE=docs/normativa/vettori/doppio-prestito/somma-estremi.tale USCITA=build/prestiti
./build/prestiti

make compila SORGENTE=docs/normativa/vettori/nucleo-semantico/osservazioni-fase-calcolate-risultati-inoltrati.tale USCITA=build/composto
./build/composto

make compila SORGENTE=docs/normativa/vettori/nucleo-semantico/grafo-scalare-annidato.tale USCITA=build/scalare
./build/scalare

make compila SORGENTE=docs/normativa/vettori/memoria-posseduta/accesso-quarto.tale USCITA=build/memoria
./build/memoria

python3 strumenti/talec.py \
  docs/normativa/vettori/moduli-multipli/libreria-firme-binarie.tale \
  docs/normativa/vettori/moduli-multipli/principale-somma.tale \
  --conserva-prodotti-modulari build/prodotti-modulari \
  -o build/moduli-multipli
./build/moduli-multipli

python3 strumenti/talec.py \
  docs/normativa/vettori/moduli-multipli/libreria-algebra.tale \
  docs/normativa/vettori/moduli-multipli/libreria-matematica-somma.tale \
  docs/normativa/vettori/moduli-multipli/principale-tre-moduli.tale \
  --conserva-prodotti-modulari build/prodotti-tre-moduli \
  -o build/tre-moduli
./build/tre-moduli

python3 strumenti/talec.py \
  docs/normativa/vettori/moduli-multipli/libreria-algebra.tale \
  docs/normativa/vettori/moduli-multipli/libreria-matematica-transitiva.tale \
  docs/normativa/vettori/moduli-multipli/libreria-calcolo-diamante.tale \
  docs/normativa/vettori/moduli-multipli/principale-diamante.tale \
  --conserva-prodotti-modulari build/prodotti-diamante \
  -o build/diamante
./build/diamante
```

Tutti gli eseguibili terminano con stato `42`. Con
`--conserva-prodotti-modulari` restano ispezionabili TALI, TALO e
`oggetti.talp` intermedi.

</details>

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
| [`docs/terminologia/`](docs/terminologia/README.md) | Repertorio terminologico e regole redazionali |
| [`src/bootstrap/`](src/bootstrap/LEGGIMI.md) | Nuclei macchina e specifiche della catena di avvio |
| [`src/seed/`](src/seed/LEGGIMI.md) | Sorgenti ufficiali in TALE-Seed e relativi artefatti seedbc |
| [`strumenti/`](strumenti/) | Oracoli, generatori e controlli di sviluppo; non sono il prodotto TALE |
| [`prove/`](prove/README.md) | Politica e materiali di prova |
| [`docs/agentic/`](docs/agentic/README.md) | Metodo operativo per agenti e automazioni |
| [`.github/`](.github/SUPPORT.md) | Integrazione continua, analisi di sicurezza, modelli di segnalazione e di richiesta di integrazione |

La disposizione segue una regola semplice: la norma dice **che cosa deve
valere**; i sorgenti realizzano quella norma; le prove producono evidenze; le
guide spiegano il sistema senza acquisire autorità normativa.

## Verifiche locali

```bash
make docs-check
make agent-check
make verifica-onda-f-host
```

`make help` elenca tutti i controlli. Le prove che eseguono direttamente binari
Mach-O richiedono macOS su Apple Silicon. Gli oracoli scritti in Python sono
strumenti di confronto e diagnosi: non sostituiscono `talec`, `taleas`,
`taleld` o la macchina Seed ufficiale.

## Governo del progetto

Le decisioni osservabili su sintassi, semantica, tipi, formati e catena degli
strumenti passano attraverso le **Proposte Normative TALE (PNT)**. Solo una PNT
indicata come **Accettata** nell’indice ufficiale è vincolante nel proprio
ambito; una Bozza resta un’ipotesi, anche quando descrive una direzione
ragionevole o possiede già un prototipo.

Il corpo del documento fondativo non viene duplicato nelle guide. In caso di
contrasto, prevalgono la PNT-0001 e le PNT Accettate secondo le regole del
processo normativo.

## Contribuire, sicurezza e supporto

Il deposito è privato; l’accesso è riservato alle persone autorizzate.

- Per contribuire: [`CONTRIBUTING.md`](CONTRIBUTING.md) e
  [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
- Per una vulnerabilità: [`SECURITY.md`](SECURITY.md), senza aprire una
  questione ordinaria.
- Per ogni altra richiesta: [`.github/SUPPORT.md`](.github/SUPPORT.md).
- Per la cronologia delle modifiche: [`CHANGELOG.md`](CHANGELOG.md).

## Licenza e citazione

TALE è distribuito con licenza [BSD 3-Clause](LICENSE), identificatore SPDX
`BSD-3-Clause`. Per citarlo si usa [`CITATION.cff`](CITATION.cff).
