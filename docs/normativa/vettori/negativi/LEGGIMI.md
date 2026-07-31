# Vettori negativi

Corpus di **rifiuto** per le prove documentali di Fase 1 (PNT-0001, PNT-0002 §7,
PNT-0003, PNT-0004). I file qui **non** devono superare i controlli dei golden
positivi in `../`.

| Cartella | Contenuto | Diagnosi tipiche |
| --- | --- | --- |
| [`a64/`](a64/) | Word AArch64 rifiutate dal catalogo minimo | `TALE-E-A64-0001` / `0002` |
| [`talo/`](talo/) | Oggetti TALO v1 malformati (≥ 10, PNT-0002 §7) | `TALE-E-TALO-0001`…`0006` |
| [`macho/`](macho/) | Mach-O **pre-firma** invalidi vs golden exit42 | magic / `__text` / `entryoff` / `LC_MAIN` / `sizeofcmds` |
| [`seed/`](seed/) | Frammenti `.seed` malformati (PNT-0008) | `TALE-E-SEED-*` (documentali) |
| [`tale/`](tale/) | Moduli `.tale` fuori F2 (PNT-0016) e F3a Bozza (PNT-0017) | `TALE-E-TALEC-*` (oracoli) |

Indice: [`catalogo.yml`](catalogo.yml). Manifesto TALO: [`talo/manifesto.yml`](talo/manifesto.yml)
(allineato: `make verifica-negativi` riusa `valida_talo` di `verifica-talo.py`).

## Coordinamento Binario B / C

Path canonico unico per TALO malformati: **`docs/normativa/vettori/negativi/talo/`**.
Non creare un secondo albero `talo-negativi/`. Binario B (`verifica-talo`) e
Binario C (`verifica-negativi`) puntano allo stesso corpus.

## Oracolo ≠ `taleld`

[`strumenti/macho42-ref.py`](../../../../strumenti/macho42-ref.py) è un **oracolo
host** (Python) per il Mach-O di riferimento (`make exit42-ref`). **Non** è
`taleld` (PNT-0005). I vettori `macho/` esercitano solo controlli strutturali
sul golden pre-firma.

## Verifica CI (senza `TOOLCHAIN_READY`)

```bash
make verifica-negativi
```

Script: [`strumenti/verifica-negativi.py`](../../../../strumenti/verifica-negativi.py).
