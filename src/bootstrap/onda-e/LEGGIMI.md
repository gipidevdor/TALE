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
| Prodotto (E2 spike) | [`nucleo/seed-lower-taleas.*`](../nucleo/seed-lower-taleas.a64.txt), [`seed-lower-taleld.*`](../nucleo/seed-lower-taleld.a64.txt) |
| Oracolo regressione | [`strumenti/seed-lower.py`](../../../strumenti/seed-lower.py) |
| Golden C2 | [`taleas.seedbc.bin`](../../seed/taleas.seedbc.bin), [`taleld.seedbc.bin`](../../seed/taleld.seedbc.bin) |
| Verifica oracolo | `make verifica-seed-lower` (resta; ≠ prodotto) |
| Verifica prodotto | `make verifica-seed-lower-prodotto` (macOS arm64; ≠ oracolo) |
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

## Come lanciare lo spike E2

Richiede **macOS Darwin arm64** (firma ad hoc + esecuzione Mach-O pre-firma).

```bash
make verifica-seed-lower-prodotto
```

Esito atteso:

```text
OK  seed-lower-taleas: /tmp/tale-seed-lower.seedbc ≡ taleas.seedbc.bin
OK  seed-lower-taleld: /tmp/tale-seed-lower-taleld.seedbc ≡ taleld.seedbc.bin
verifica-seed-lower-prodotto OK …
```

Manuale (equivalente):

```bash
cp src/bootstrap/nucleo/seed-lower-taleas.macho.pre.bin /tmp/sl-taleas
chmod +x /tmp/sl-taleas && codesign -s - --force /tmp/sl-taleas
rm -f /tmp/tale-seed-lower.seedbc && /tmp/sl-taleas
cmp /tmp/tale-seed-lower.seedbc src/seed/taleas.seedbc.bin

cp src/bootstrap/nucleo/seed-lower-taleld.macho.pre.bin /tmp/sl-taleld
chmod +x /tmp/sl-taleld && codesign -s - --force /tmp/sl-taleld
rm -f /tmp/tale-seed-lower-taleld.seedbc && /tmp/sl-taleld
cmp /tmp/tale-seed-lower-taleld.seedbc src/seed/taleld.seedbc.bin
```

Oracolo D (invariato, anche su Linux CI):

```bash
make verifica-seed-lower
```

Ponte host E3 (`abbassa.seed` via `seed-interprete`; **non** prodotto, **non**
sostituisce hex E2; analogia PNT-0010):

```bash
make verifica-abbassa-host
```

Vedi [`src/seed/LEGGIMI.md`](../../seed/LEGGIMI.md) § abbassa. Emissione
strutturata: PNT-0012 Bozza (norma parallela).

### Ambito dello spike (onesto)

I nuclei implementano la **emissione flattened** SPEC §5 con canone
incorporato (TALO 177 / Mach-O 20480), equivalente al risultato di
`TaleasExit42` / `Taleld(TaloCanone)`. **Non** includono ancora lexer/parser
LL(1) sul testo `.seed` (Passo 1–3 della pipeline SPEC §1): quello resta
lavoro E3/E4 verso lettura ingresso UTF-8. Accettazione E2 = `cmp` sul
seedbc emesso ≡ golden C2; nessun bump golden.

## Checklist E0–E5

| Slice | Stato | Nota |
| --- | --- | --- |
| **E0** | In main (#22) | Issue, freeze, LEGGIMI, puntatori |
| **E1** | Documentata qui | hex/nucleo; contratto; oracolo = regressione |
| **E2** | In main (#23) | `taleas`+`taleld` nucleo ≡ golden; `verifica-seed-lower-prodotto` |
| **E3** | In corso | `abbassa.seed` + `make verifica-abbassa-host` (host); hex E2 resta; seed-vm = E5 |
| **E4** | — | Make/CI prodotto + smoke invariati |
| **E5** | — | Chiusura / freeze post-E / abbassa su seed-vm |

## Fuori scope

Onda F / `talec` / chiusura §50 / maturare PNT-0011 / Seed-su-VM / presentare
l’oracolo Python come prodotto.

## Riferimenti

- Issue [#21](https://github.com/gpicchiarelli/TALE/issues/21) (Onda E)
- Predecessore [#10](https://github.com/gpicchiarelli/TALE/issues/10) (Onda D)
- PNT-0005, PNT-0007, PNT-0008, PNT-0009
- [`progetto-tale.md`](../../../docs/agentic/progetto-tale.md) §9
- Skill `primo-traguardo`
