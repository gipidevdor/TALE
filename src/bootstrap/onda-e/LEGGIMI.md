<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Onda E — lower prodotto (nucleo/hex)

Questa directory documenta l’**Onda E** (aperta / WIP): lower **prodotto**
`.seed` → seedbc v1 in bootstrap macchina, byte-identico ai golden C2.
Successore di [Onda D](../onda-d/LEGGIMI.md) (oracolo chiuso con D5).

Tracking: [#21](https://github.com/gpicchiarelli/TALE/issues/21).

## Nota umana — CI Actions / billing

GitHub Actions su `main` è **bloccata da billing/spending** (job non avviati),
non da regressione codice. Lo sblocco account/spending è a carico umano; gli
agent verificano in locale finché Actions non riparte. Dopo lo sblocco:
rieseguire i workflow su `main`.

## Strategia (E1 — bloccata)

**Lower prodotto = nucleo/hex AArch64** sotto [`nucleo/`](../nucleo/LEGGIMI.md),
stesso modello di `seed-vm` (Onda C / PNT-0007).

Motivazione:

- parity con gli altri nuclei macchina documentati;
- accettazione = byte-identico ai golden C2 (niente euristica);
- niente chicken-egg lower↔Seed (Seed-su-VM rinviato; PNT-0005 ammette bootstrap macchina).

| Cosa | Percorso |
| --- | --- |
| Specifica | [`SPEC-seed-lower.md`](../SPEC-seed-lower.md) |
| Prodotto (WIP) | `src/bootstrap/nucleo/` — lower hex/AArch64 (E2+) |
| Oracolo regressione | [`strumenti/seed-lower.py`](../../../strumenti/seed-lower.py) |
| Golden C2 | [`taleas.seedbc.bin`](../../seed/taleas.seedbc.bin), [`taleld.seedbc.bin`](../../seed/taleld.seedbc.bin) |
| Verifica oracolo | `make verifica-seed-lower` (resta; ≠ prodotto) |
| Freeze | [`docs/agentic/coordinamento-onde.md`](../../../docs/agentic/coordinamento-onde.md) |

### Interfaccia prevista

```text
ingresso:  moduli ufficiali .seed (PNT-0008 / PNT-0009)
emissione: seedbc v1 byte-identico ai golden C2
rifiuti:   TALE-E-SEEDLOW-* (catalogo SPEC-seed-lower)
```

Codici rifiuto (SPEC):

| Codice | Significato |
| --- | --- |
| `TALE-E-SEEDLOW-0001` | Rifiuto lexer/parser (PNT-0008) |
| `TALE-E-SEEDLOW-0002` | Modulo non conforme PNT-0009 |
| `TALE-E-SEEDLOW-0003` | Nome procedura / variabile irrisolto |
| `TALE-E-SEEDLOW-0004` | Tipo o arità incongruente rispetto al profilo |
| `TALE-E-SEEDLOW-0005` | Overflow `rel32` o destinazione fuori codice |
| `TALE-E-SEEDLOW-0006` | Opcode/id non in `seedbc-opcode.yml` v1 |
| `TALE-E-SEEDLOW-0007` | Uscita ≠ golden (oracolo / verifica D4) |

### Criterio di accettazione

Emissione prodotto ≡ golden C2 (`cmp` / SHA). Se diverge → bug del nucleo,
**non** bump golden. Nessuna PNT nuova se non cambia formato seedbc / grammatica.
Niente bump `*.seed` / `*.seedbc.*` in E0–E2 senza issue/PNT esplicita.

## Classificazione (PNT-0005)

- Il lower in `nucleo/` **è** il percorso prodotto bootstrap (non ancora
  `taleas`/`taleld` in TALE).
- [`seed-lower.py`](../../../strumenti/seed-lower.py) resta **solo** oracolo di
  regressione CI (Onda D) — analogia PNT-0010; **non** presentarlo come prodotto.
- `.github/TOOLCHAIN_READY` resta giustificato dagli smoke C3; non = compilatore
  TALE completo.

## Catena e2e attesa

```text
.seed --(lower prodotto nucleo/hex)--> ≡ .seedbc.bin
     --(seed-vm)--> golden TALO/Mach-O / exit 42

parallelo CI:
.seed --(seed-lower.py oracolo)--> ≡ .seedbc.bin   # regressione D
```

Oracolo D + smoke C3 restano invariati (`make verifica-seed-lower`,
`seed-run-taleas` / `seed-run-taleld`).

## Checklist E0–E5

| Slice | Stato | Nota |
| --- | --- | --- |
| **E0** | WIP (questa igiene) | Issue, freeze, LEGGIMI, puntatori |
| **E1** | Documentata qui | hex/nucleo; contratto; oracolo = regressione |
| **E2** | Non iniziata | Spike `taleas.seed` ≡ golden |
| **E3** | — | `taleld.seed` ≡ golden |
| **E4** | — | Make/CI prodotto + smoke invariati |
| **E5** | — | Chiusura / freeze post-E |

## Fuori scope

Onda F / `talec` / chiusura §50 / maturare PNT-0011 / Seed-su-VM / presentare
l’oracolo Python come prodotto.

## Riferimenti

- Issue [#21](https://github.com/gpicchiarelli/TALE/issues/21) (Onda E)
- Predecessore [#10](https://github.com/gpicchiarelli/TALE/issues/10) (Onda D)
- PNT-0005, PNT-0007, PNT-0008, PNT-0009
- [`progetto-tale.md`](../../../docs/agentic/progetto-tale.md) §9
- Skill `primo-traguardo`
