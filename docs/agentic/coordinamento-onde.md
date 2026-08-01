# Coordinamento onde parallele — freeze map

Regole anti-collisione tra chat/agent che lavorano in parallelo sulla roadmap
TALE. **Onda C3 (Seed VM) è chiusa** ([#8](https://github.com/gpicchiarelli/TALE/issues/8)).
**Onda D (lower Seed) è chiusa** ([#10](https://github.com/gpicchiarelli/TALE/issues/10)):
norma 0008/0009 Accettate, SPEC lower, oracolo `verifica-seed-lower`, CI e
smoke C3 invariati. **Onda E (lower prodotto) è chiusa**
([#21](https://github.com/gpicchiarelli/TALE/issues/21)): **E4/E5** —
`abbassa` su seed-vm (taleas+taleld); hex E2 deprecato come path primario;
PNT-0012 Accettata. **Onda F è attuata fino a F3km**: PNT-0013 e
PNT-0016…0315 Accettate, con catena prodotto verificabile fino a Mach-O/exit 42.
Freeze attivo = path
caldi **post-E**; sync prima di toccare lower, body `.seed` o golden.

Prima di aprire PR su path «caldi», sincronizzare con l’owner dell’ambito.

## Nota umana — CI Actions / billing

Actions su `main` risulta bloccata da **billing/spending** (job non avviati),
non da regressione codice. Sblocco a carico umano; agent verificano in locale.
Vedi anche [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).

## Path in freeze (non modificare senza sync)

| Path / pattern | Motivo |
| --- | --- |
| Body `src/seed/*.seed` (scrittura) | Sync — lower prodotto (Onda E) / bump lessico |
| `src/seed/taleas.seedbc.*` / `taleld.seedbc.*` | Golden C2 flattened — read-only salvo PNT Accettata |
| `src/seed/abbassa.seedbc.*` / `abbassa-taleld.seedbc.*` / `abbassa-talec.seedbc.*` / `abbassa-taleld-strutturato.seedbc.*` | Golden strutturati — sync se si rigenera (`--write` / fixture flags) |
| `src/seed/abbassa.seed` (blocchi `EmettiSeedbc*Canone`) | Fixture embed — sync: `genera-abbassa-fixture-embed.py` dopo `--talec` / `--taleld-strutturato --write` |
| `src/seed/talec.seedbc.*` / `talec-talo.seedbc.*` / `taleld-strutturato.seedbc.*` | Seedbc F2b — sync se si rigenera (`--talec` / `--talec-talo` / `--taleld-strutturato`) |
| `src/bootstrap/SPEC-seed-lower.md` | Contratto lower — sync se cambia criterio byte-identico |
| `strumenti/seed-lower*` | Oracolo regressione — sync se cambia contratto |
| `docs/normativa/proposte/PNT-0007*` | Accettata — non riscrivere il body |
| `docs/assets/tale-hero.*` | Asset hero — ownership dedicata |
| `docs/assets/tale-{og,square,banner,mark}.*` | Bundle manifesto (stesso stile hero) — sync con owner hero |

## Path scongelati (salvo sync strutturale)

| Path / pattern | Nota |
| --- | --- |
| `src/bootstrap/nucleo/seed-vm*` | C3 chiusa; sync prima di modifiche strutturali |
| `src/bootstrap/nucleo/**` (altri) | Nuclei writer/encode / **lower E** — sync strutturale |
| `PNT-0008*` / `PNT-0009*` | Accettate (Onda D); non riscrivere body senza PNT |

## Owner di ambito — Onda E (chiusa; E4/E5)

| Ambito | Branch tipico | Stato |
| --- | --- | --- |
| **E0** Igiene / freeze / LEGGIMI | `main` (#22) | In main (#21) |
| **E1** Design hex/nucleo (storico) | `main` (#22) | Documentato in `onda-e/LEGGIMI` |
| **E2** Spike lower hex (intermedio) | `main` (#23) | **Deprecato** path primario; `verifica-seed-lower-hex-e2` |
| **E3** Seed + PNT seedbc strutturato | `main` (Slice 1) | `abbassa.seed` + PNT-0012 Accettata + host |
| **E4** Make/CI + abbassa su VM | `onda-e-e4-abbassa-vm` | prodotto = VM/abbassa taleas+taleld |
| **E5** Chiusura / deprecare hex E2 | `main` (#21) | **Chiusa** — VM+host taleas/taleld |

## Owner di ambito (storico Onda D — chiusa)

| Ambito | Branch | Esito |
| --- | --- | --- |
| **D0** Igiene | `onda-d-d0-igiene` | Merged |
| **D1** PNT-0008 | `onda-d-d1-pnt-0008` | Accettata |
| **D2** PNT-0009 | `onda-d-d2-pnt-0009` | Accettata |
| **D3** SPEC lower | `onda-d-d3-spec-lower` | Merged |
| **D4** Oracolo lower | `onda-d-d4-lower-oracolo` | Merged |
| **D5** Integrazione | `onda-d-d5-integrazione` | CI + chiusura #10 |

`seed-lower.py` ≠ `taleas`/`taleld` (PNT-0005); resta oracolo regressione sotto
Onda E. Marker `.github/TOOLCHAIN_READY` resta (smoke C3); non = compilatore
TALE completo.

## Terminologia

Usare **piattaforma** (non «bersaglio») per architettura / formato eseguibile.
Allineato a PNT-0001 e alle regole agentic del repository.

## Lavoro parallelo ammesso

| Ambito | Path tipici |
| --- | --- |
| Vettori / oracoli esistenti | `docs/normativa/vettori/`, `strumenti/verifica-*`, smoke C3 |
| Prove negative | `prove/`, `vettori/negativi/` (senza bump golden seedbc) |
| Docs / freeze E0–E1 | `onda-e/LEGGIMI`, coordinamento, puntatori agentic |
| PNT oltre Seed | nuove PNT / INDICE — sync se tocca lower / Fase 6 |
| Hero | solo owner `docs/assets/tale-hero.*` |
| `talec` F2/F3 | `src/seed/talec*`; sync freeze prima di modificare `.seed` o rigenerare seedbc |
| Oracolo PNT-0016 | `verifica-exit42-tale`, `exit42.tale.txt`, `negativi/tale/` |

Oracoli host restano consentiti come prova; non sono `taleas`/`taleld`
(PNT-0005 / analogia PNT-0010).

## Orizzonte (E chiusa; F documentata)

| Onda | Stato | Obiettivo |
| --- | --- | --- |
| **E** | **Chiusa** (#21) | `abbassa`@VM taleas+taleld; host ≡ golden; hex E2 deprecato; PNT-0012 Accettata |
| **F** | **F3km attuato** | PNT-0013 e PNT-0016…0315 Accettate; 299 profili verificati; e2e seed-vm → exit 42; `onda-f/LEGGIMI` |

## Griglia per le nuove onde

Da PNT-0318 in avanti, ogni onda candidata registra due coordinate:

- **asse verticale:** sorgente → analisi → semantica → abbassamento →
  macchina → oggetto → eseguibile;
- **asse orizzontale:** letterali → nomi → espressioni → procedure →
  variabili → selezione → iterazione → tipi composti → memoria.

Il resoconto dell'onda indica inoltre il nuovo programma compilabile, il nuovo
errore diagnosticabile e l'evidenza riproducibile. Un mero incremento di una
soglia non costituisce una nuova onda, salvo attraversamento di una codifica o
rimozione documentata di un limite architetturale. Analisi storica:
[`ANALISI-ONDA-F.md`](../progetto/ANALISI-ONDA-F.md).

Mappa completa: [`progetto-tale.md`](progetto-tale.md) §9.
Guida E (chiusa): [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).
Guida F: [`src/bootstrap/onda-f/LEGGIMI.md`](../../src/bootstrap/onda-f/LEGGIMI.md).
Path primario lower = `verifica-seed-lower-prodotto` (VM).
