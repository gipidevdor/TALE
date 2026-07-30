# Coordinamento onde parallele — freeze map

Regole anti-collisione tra chat/agent che lavorano in parallelo sulla roadmap
TALE. **Onda C3 (Seed VM) è chiusa** ([#8](https://github.com/gpicchiarelli/TALE/issues/8)).
**Onda D (lower Seed) è chiusa** ([#10](https://github.com/gpicchiarelli/TALE/issues/10)):
norma 0008/0009 Accettate, SPEC lower, oracolo `verifica-seed-lower`, CI e
smoke C3 invariati. **Onda E (lower prodotto) è aperta**
([#21](https://github.com/gpicchiarelli/TALE/issues/21)): **E3 in corso** —
cammino Seed (`abbassa`) + PNT seedbc strutturato; hex E2 = smoke intermedio
in `src/bootstrap/nucleo/`; oracolo host solo regressione. Freeze attivo = path
caldi **post-D / E**; sync prima di toccare lower, body `.seed` o golden.

Prima di aprire PR su path «caldi», sincronizzare con l’owner dell’ambito.

## Nota umana — CI Actions / billing

Actions su `main` risulta bloccata da **billing/spending** (job non avviati),
non da regressione codice. Sblocco a carico umano; agent verificano in locale.
Vedi anche [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).

## Path in freeze (non modificare senza sync)

| Path / pattern | Motivo |
| --- | --- |
| Body `src/seed/*.seed` (scrittura) | Sync — lower prodotto (Onda E) / bump lessico |
| `src/seed/*.seedbc.*` | Golden C2 — read-only salvo bump esplicito (PNT/issue) |
| `src/bootstrap/SPEC-seed-lower.md` | Contratto lower — sync se cambia criterio byte-identico |
| `strumenti/seed-lower*` | Oracolo regressione — sync se cambia contratto |
| `docs/normativa/proposte/PNT-0007*` | Accettata — non riscrivere il body |
| `docs/assets/tale-hero.*` | Asset hero — ownership dedicata |

## Path scongelati (salvo sync strutturale)

| Path / pattern | Nota |
| --- | --- |
| `src/bootstrap/nucleo/seed-vm*` | C3 chiusa; sync prima di modifiche strutturali |
| `src/bootstrap/nucleo/**` (altri) | Nuclei writer/encode / **lower E** — sync strutturale |
| `PNT-0008*` / `PNT-0009*` | Accettate (Onda D); non riscrivere body senza PNT |

## Owner di ambito — Onda E (aperta; E3 in corso)

| Ambito | Branch tipico | Stato |
| --- | --- | --- |
| **E0** Igiene / freeze / LEGGIMI | `main` (#22) | In main (#21) |
| **E1** Design hex/nucleo (storico) | `main` (#22) | Documentato in `onda-e/LEGGIMI` |
| **E2** Spike lower hex (intermedio) | `main` (#23) | Smoke: taleas+taleld nucleo ≡ golden |
| **E3** Seed + PNT seedbc strutturato | `onda-e-e3-docs` / parallel PNT·abbassa | **In corso** — parse reale + PNT |
| **E4** Make/CI + abbassa su VM | `onda-e-e4-integrazione` | — |
| **E5** Chiusura / deprecare hex E2 | `onda-e-e5-chiusura` | — |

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

Oracoli host restano consentiti come prova; non sono `taleas`/`taleld`
(PNT-0005 / analogia PNT-0010).

## Orizzonte (E aperta — E3 in corso; F documentata)

| Onda | Stato | Obiettivo |
| --- | --- | --- |
| **E** | **Aperta** (#21); **E3 in corso** | Lower reale in Seed + PNT strutturato; hex E2 = smoke intermedio; oracolo host solo regressione |
| **F** | Orizzonte | Verso Fase 6 (`talec` / §50 residue) — solo norma/roadmap; non chiudere §50 in 0008/0009 |

Mappa completa: [`progetto-tale.md`](progetto-tale.md) §9.
Guida: [`src/bootstrap/onda-e/LEGGIMI.md`](../../src/bootstrap/onda-e/LEGGIMI.md).
Gate D5-su-`main` soddisfatto; smoke nucleo = E2 (intermedio); cammino = E3+.
