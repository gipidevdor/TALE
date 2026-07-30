# Prove

Le prove della **catena ufficiale** saranno in TALE (e nei vettori golden
documentali sotto `docs/normativa/vettori/`).

**Non** si mantiene un’implementazione parallela in C/Zig/Rust degli strumenti
(`taleas`, `taleld`, …). Vedi [PNT-0005](../docs/normativa/proposte/PNT-0005-strumenti-in-tale.md).

Bootstrap ammesso (PNT-0001 §35): codice macchina → assemblatore minimo →
TALE-Seed → strumenti in TALE.

## Oracolo host ≠ `taleld`

[`strumenti/macho42-ref.py`](../strumenti/macho42-ref.py) (`make exit42-ref`) è un
**oracolo di prova** su host Python: genera e verifica un Mach-O di riferimento
allineato a PNT-0003/0004. **Non** è `taleld`, non sostituisce il collegatore
ufficiale e non autorizza il marker `.github/TOOLCHAIN_READY`.

Stesso confine per gli script di verifica:

| Script | Ruolo | Non è |
| --- | --- | --- |
| `macho42-ref.py` | oracolo Mach-O exit 42 | `taleld` |
| `verifica-vettori.py` | coerenza golden positivi | `taleas` / `taleld` |
| `verifica-negativi.py` | corpus negativo deve essere rifiutato | `taleas` / `taleld` |

## Corpus negativo

Path condiviso Binario B/C:
[`docs/normativa/vettori/negativi/`](../docs/normativa/vettori/negativi/LEGGIMI.md)
(A64 rifiutato, TALO malformati, Mach-O pre-firma invalidi).

```bash
make verifica-negativi
```

Policy: solo artefatti documentali e script host; **niente** sorgenti C/Zig/Rust
sotto `prove/` o `src/` (già controllato da `make docs-check`).

## Binario E — `taleas` profilo exit42

```bash
make prova-taleas-exit42
```

Oracolo Onda C: A64 → TALO golden bit-identico. Non è il prodotto `taleas`.
Dettaglio: [taleas-exit42.md](taleas-exit42.md).

## Binario F — `taleld` profilo exit42

Dopo Onda C (PNT-0010), la prova focalizzata sul collegatore Seed:

```bash
make prova-taleld-exit42
```

Esegue `Taleld(exit42.talo.bin)` via interprete host e richiede bit-identità
con [`exit42.macho.pre.bin`](../docs/normativa/vettori/exit42.macho.pre.bin)
(SHA-256 `46c8ec584e935aa0ffdf97e32061591bd7cab22285339e24552dbb858aaa4679`),
con riferimento alla mappa
[`exit42.macho.mappa.md`](../docs/normativa/vettori/exit42.macho.mappa.md).

È un oracolo di verifica, **non** il prodotto `taleld`; non attiva
`.github/TOOLCHAIN_READY`.

## Oracoli host ≠ prodotti ufficiali

| Comando | Cosa fa | È `taleld` / `taleas`? |
| --- | --- | --- |
| `make exit42-ref` | Genera Mach-O (Python), firma ad hoc, exit 42 | No |
| `make verifica-onda-c` | Interprete Seed vs golden TALO/Mach-O pre | No |
| `make prova-exit42-run` | Firma ad hoc + run su Mach-O **pre** esistente | No |

Procedura firma/run (Binario G):
[`docs/normativa/vettori/firma-e-run-exit42.md`](../docs/normativa/vettori/firma-e-run-exit42.md).
Solo Darwin arm64; CI Linux non lo esegue (condizione
`runner.os == 'macOS' && runner.arch == 'ARM64'`). Nessuna certificazione né
`TOOLCHAIN_READY`.

## Oracolo Onda C ≠ prodotto finale

Finché gli strumenti non sono emessi in TALE, le prove sotto questa directory
(e i target Makefile collegati) usano l’**interprete Seed host**
([PNT-0010](../docs/normativa/proposte/PNT-0010-onda-c-runtime-seed.md)): è un
oracolo di verifica, **non** `taleas`/`taleld` ufficiali, e **non** attiva
`.github/TOOLCHAIN_READY`.

| Prova | Target | Note |
| --- | --- | --- |
| [taleas-exit42.md](taleas-exit42.md) | `make prova-taleas-exit42` | Binario E: `exit42.a64.txt` → golden TALO |
