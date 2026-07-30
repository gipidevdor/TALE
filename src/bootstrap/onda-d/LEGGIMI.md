# Onda D — lower Seed (oracolo di riproducibilità)

Questa directory documenta l’**Onda D4**: oracolo host che abbassa i moduli
ufficiali `.seed` a seedbc v1 **byte-identico** ai golden C2.

## Strategia

Layout **flattened** (SPEC-seed-lower §5): un unico stream da `_ingresso` a
`halt`, senza `call`/`ret` nominati — stesso contratto di
[`MAPPA-seedbc.md`](../../seed/MAPPA-seedbc.md).

| Cosa | Percorso |
| --- | --- |
| Specifica | [`SPEC-seed-lower.md`](../SPEC-seed-lower.md) |
| Oracolo | [`strumenti/seed-lower.py`](../../../strumenti/seed-lower.py) |
| Golden | [`taleas.seedbc.bin`](../../seed/taleas.seedbc.bin), [`taleld.seedbc.bin`](../../seed/taleld.seedbc.bin) |
| Verifica | `make verifica-seed-lower` |
| Corpus negativo | [`docs/normativa/vettori/negativi/seed/`](../../../docs/normativa/vettori/negativi/seed/) |

## Classificazione (PNT-0005)

- **Non** è `taleas` né `taleld`.
- **Non** abilita `.github/TOOLCHAIN_READY`.
- È un oracolo di **riproducibilità** del lower (prova CI / locale), analogo a
  `seed-interprete.py` / PNT-0010 — non il lower **prodotto** (Onda E:
  nucleo/hex o Seed-su-VM).

## Come far girare

```bash
make verifica-seed-lower
# oppure:
python3 strumenti/seed-lower.py
```

Esito atteso: emissione ≡ `src/seed/taleas.seedbc.bin` e
`taleld.seedbc.bin` (cmp/SHA); rifiuti deterministici sul corpus negativo
Seed (codici `TALE-E-SEED-*` del catalogo).

## Catena (D4 vs D5)

```text
.seed --(verifica-seed-lower)--> ≡ .seedbc.bin
     --(seed-run-taleas/taleld, Onda C3 / D5)--> golden TALO/Mach-O / exit 42
```

Il wiring CI completo e gli smoke C3 invariati sono **Onda D5**.

## Riferimenti

- Issue [#10](https://github.com/gpicchiarelli/TALE/issues/10)
- PNT-0005, PNT-0008, PNT-0009, PNT-0007
- Freeze: [`docs/agentic/coordinamento-onde.md`](../../../docs/agentic/coordinamento-onde.md)
