# Onda D — lower Seed (oracolo di riproducibilità)

Questa directory documenta l’**Onda D** (chiusa con D5): norma Seed (0008/0009),
SPEC lower, oracolo host che abbassa i moduli ufficiali `.seed` a seedbc v1
**byte-identico** ai golden C2, wiring CI e smoke C3 invariati.

## Strategia

Layout **flattened** (SPEC-seed-lower §5): un unico stream da `_ingresso` a
`halt`, senza `call`/`ret` nominati — stesso contratto di
[`MAPPA-seedbc.md`](../../seed/MAPPA-seedbc.md).

| Cosa | Percorso |
| --- | --- |
| Specifica | [`SPEC-seed-lower.md`](../SPEC-seed-lower.md) |
| Oracolo | [`strumenti/seed-lower.py`](../../../strumenti/seed-lower.py) |
| Golden | [`taleas.seedbc.bin`](../../seed/taleas.seedbc.bin), [`taleld.seedbc.bin`](../../seed/taleld.seedbc.bin) |
| Verifica | `make verifica-seed-lower` (anche CI Docs Ubuntu + macOS) |
| Corpus negativo | [`docs/normativa/vettori/negativi/seed/`](../../../docs/normativa/vettori/negativi/seed/) |

## Classificazione (PNT-0005)

- **Non** è `taleas` né `taleld`.
- **Non** abilita da solo `.github/TOOLCHAIN_READY` (il marker resta giustificato
  dagli smoke C3 VM; non è «compilatore TALE completo»).
- È un oracolo di **riproducibilità** del lower (prova CI / locale), analogo a
  `seed-interprete.py` / PNT-0010 — non il lower **prodotto** (Onda E aperta:
  nucleo/hex — [`onda-e/LEGGIMI.md`](../onda-e/LEGGIMI.md), [#21](https://github.com/gpicchiarelli/TALE/issues/21)).

## Catena e2e (D5)

```text
.seed --(verifica-seed-lower)--> ≡ .seedbc.bin
     --(seed-run-taleas/taleld)--> golden TALO/Mach-O / exit 42
```

1. `make verifica-seed-lower` — emissione oracolo ≡ golden `*.seedbc.bin`.
2. `make verifica-seedbc` — formato header/opcode (senza eseguire la VM).
3. `make seed-run-taleas` / `make seed-run-taleld` (Darwin arm64) — VM macchina
   su seedbc → golden TALO / Mach-O pre + exit 42.

## Come far girare

```bash
make verifica-seed-lower
# oppure:
python3 strumenti/seed-lower.py
```

Esito atteso: emissione ≡ `src/seed/taleas.seedbc.bin` e
`taleld.seedbc.bin` (cmp/SHA); rifiuti deterministici sul corpus negativo
Seed (codici `TALE-E-SEED-*` del catalogo).

## Riferimenti

- Issue [#10](https://github.com/gpicchiarelli/TALE/issues/10) (Onda D)
- PNT-0005, PNT-0008, PNT-0009, PNT-0007
- Freeze / E aperta: [`docs/agentic/coordinamento-onde.md`](../../../docs/agentic/coordinamento-onde.md)
- Onda E: [`onda-e/LEGGIMI.md`](../onda-e/LEGGIMI.md) · [#21](https://github.com/gpicchiarelli/TALE/issues/21)
- Mappa D→E→F: [`docs/agentic/progetto-tale.md`](../../../docs/agentic/progetto-tale.md)
