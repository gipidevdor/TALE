# Coordinamento onde parallele — freeze map

Regole anti-collisione tra chat/agent che lavorano in parallelo sulla roadmap
TALE. **Onda C3 (Seed VM) è chiusa** ([#8](https://github.com/gpicchiarelli/TALE/issues/8)):
path `seed-vm*` scongelati salvo sync esplicito con l’owner. Freeze attivo =
**Onda D** ([#10](https://github.com/gpicchiarelli/TALE/issues/10)).

Prima di aprire PR su path «caldi», sincronizzare con l’owner dell’ambito o
attendere il merge della loro onda.

## Path in freeze (non modificare senza sync)

| Path / pattern | Motivo |
| --- | --- |
| `docs/normativa/proposte/PNT-0008*` | **Onda D1** — grammatica LL(1) Seed (Bozza → Accettata) |
| `docs/normativa/proposte/PNT-0009*` | **Onda D2** — forma moduli Seed (dopo 0008) |
| `src/bootstrap/SPEC-seed-lower.md` | **Onda D3** — specifica lower `.seed`→seedbc (merge) |
| `strumenti/seed-lower*` | **Onda D4** — oracolo lower (non prodotto; owner D4) |
| Body `src/seed/*.seed` (scrittura) | Solo **owner Onda D**; lettura ok per smoke/oracoli |
| `docs/normativa/proposte/PNT-0007*` | Accettata — non riscrivere il body |
| `docs/assets/tale-hero.*` | Asset hero — ownership dedicata |

## Path scongelati post-C3 (salvo sync)

| Path / pattern | Nota |
| --- | --- |
| `src/bootstrap/nucleo/seed-vm*` | C3 chiusa; sync prima di modifiche strutturali |
| `src/seed/*.seedbc.*` | Golden C2 — read-only salvo bump esplicito (PNT/issue) |
| `src/bootstrap/nucleo/**` (altri) | Nuclei writer/encode — sync prima di toccare |

## Owner di ambito (Onda D)

Prevale questa tabella (branch + path). Aggiornare qui a ogni cambio di freeze.

| Ambito | Branch | Path consentiti |
| --- | --- | --- |
| **D0** Igiene | `onda-d-d0-igiene` | `coordinamento-onde.md`, puntatori agentic (`AGENTS.md`, `progetto-tale.md`, skill), issue #10 |
| **D1** PNT-0008 | `onda-d-d1-pnt-0008` | `PNT-0008*`, `INDICE.md`, issue discussione |
| **D2** PNT-0009 | `onda-d-d2-pnt-0009` | `PNT-0009*`, `INDICE.md` (Accettata solo dopo D1) |
| **D3** SPEC lower | `onda-d-d3-spec-lower` | `SPEC-seed-lower.md`, `MAPPA-seedbc.md` (contratto) |
| **D4** Oracolo lower | `onda-d-d4-lower-oracolo` | `strumenti/seed-lower*`, `make verifica-seed-lower`, docs onda-d |
| **D5** Integrazione | `onda-d-d5-integrazione` | CI, CHANGELOG, checklist #10; **non** toccare `TOOLCHAIN_READY` se smoke C3 verdi |

Durante Onda D: scrittura body `.seed` solo owner D; non presentare
`seed-lower.py` come `taleas`/`taleld` (PNT-0005). Marker
`.github/TOOLCHAIN_READY` resta (smoke C3); non rimuoverlo in D0–D5.

## Terminologia

Usare **piattaforma** (non «bersaglio») per architettura / formato eseguibile.
Allineato a PNT-0001 e alle regole agentic del repository.

## Lavoro parallelo ammesso (path disgiunti dal freeze D)

| Ambito | Path tipici |
| --- | --- |
| Vettori / oracoli esistenti | `docs/normativa/vettori/`, `strumenti/verifica-*`, smoke C3 invariati |
| Prove negative | `prove/`, `vettori/negativi/` (senza bump golden seedbc) |
| PNT oltre 0009 (non D) | nuove PNT / INDICE — sync se tocca `richiede: 0008|0009` |
| Hero | solo owner `docs/assets/tale-hero.*` |

Oracoli host restano consentiti come prova; non sono `taleas`/`taleld`
(PNT-0005 / analogia PNT-0010).

## Orizzonte post-D (non freeze attivo)

| Onda | Obiettivo (documentato, non WIP contemporaneo a D) |
| --- | --- |
| **E** | Lower **prodotto** (bootstrap/hex o Seed-su-VM); oracolo solo regressione |
| **F** | Verso Fase 6 (`talec` / §50 residue) — solo norma/roadmap |

Non aprire E finché D5 non è su `main`.
