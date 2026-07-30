# Prova: percorso taleas exit42 vs golden TALO

**Binario E** (post–Onda C). Verifica riproducibile che il profilo exit42 di
`taleas.seed`, eseguito dall’**oracolo** Onda C, produce byte identici a
[`docs/normativa/vettori/exit42.talo.bin`](../docs/normativa/vettori/exit42.talo.bin).

## Classificazione

| È | Non è |
| --- | --- |
| Oracolo host (interprete Seed, PNT-0010) | Prodotto ufficiale `taleas` in TALE |
| Prova documentata su golden autoritativi | Marker `.github/TOOLCHAIN_READY` |
| Percorso `exit42.a64.txt` → TALO v1 | `taleld` / Mach-O (→ Binario F) |

Vedi [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) §5.5 e
[PNT-0010](../docs/normativa/proposte/PNT-0010-onda-c-runtime-seed.md).

## Come lanciare

```bash
make prova-taleas-exit42
# oppure:
python3 strumenti/prova-taleas-exit42.py
```

Dipende da `strumenti/seed-interprete.py` (stesso runtime di
`make verifica-onda-c`), ma confronta **solo** il ramo assemblatore → TALO.

## Confronto SHA-256

| Artefatto | Dimensione | SHA-256 |
| --- | --- | --- |
| `exit42.talo.bin` (golden) | 177 byte | `90a11121487720d9aa2add25812567a759079c56182f836500a2d3beb4bf0ea0` |

La prova esegue:

1. `Taleas(byte di exit42.a64.txt)` → deve coincidere col golden;
2. `TaleasExit42()` → stesso risultato;
3. i due percorsi devono essere identici tra loro.

Esito atteso: uscita 0 e messaggi `OK` / `prova-taleas-exit42 OK`.

## Relazione con altri target

| Target | Ambito |
| --- | --- |
| `make verifica-onda-c` | TALO **e** Mach-O pre-firma (oracolo completo) |
| `make prova-taleas-exit42` | Solo percorso taleas → `exit42.talo.bin` (questo file) |
| `make verifica-vettori` | Coerenza statica dei golden (senza eseguire Seed) |
| `make exit42-ref` | Oracolo Mach-O host (`macho42-ref.py`), non Seed |
