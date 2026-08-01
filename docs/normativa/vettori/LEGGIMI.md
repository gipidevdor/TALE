# Vettori di prova (golden)

Artefatti documentali e binari di riferimento per il traguardo «eseguibile 42»
(PNT-0001 §36, PNT-0002, PNT-0003 §5.5, PNT-0004).

| File | Contenuto |
| --- | --- |
| [exit42.tale.txt](exit42.tale.txt) | Sorgente TALE minimo F2 (`restituisce 42.`; PNT-0016 Accettata) |
| [exit42-sia.tale.txt](exit42-sia.tale.txt) | Sorgente TALE F3a (`sia`+nome; PNT-0017 Accettata) |
| [exit42.a64.txt](exit42.a64.txt) | Sorgente assembly minimo (mnemonici PNT-0003) |
| [exit42.codice.hex](exit42.codice.hex) / [.bin](exit42.codice.bin) | Payload `CODICE` (12 byte LE) |
| [exit42.talo.hex](exit42.talo.hex) / [.bin](exit42.talo.bin) | Oggetto **TALO v1** con `_inizio` |
| [exit42.macho.pre.hex](exit42.macho.pre.hex) / [.bin](exit42.macho.pre.bin) | Mach-O **pre-firma** (`MH_EXECUTE`, oracolo `--no-sign`) |
| [catalogo-a64-minimo.yml](catalogo-a64-minimo.yml) | Catalogo dichiarativo AArch64 minimo |
| [exit42.macho.mappa.md](exit42.macho.mappa.md) | Layout Mach-O dell’oracolo |
| [firma-e-run-exit42.md](firma-e-run-exit42.md) | Stadio firma ad hoc + run exit 42 (Binario G; non `taleld`) |
| [roundtrip-a64.md](roundtrip-a64.md) | Prove documentali encode/decode A64 (Fase 1) |
| [negativi/](negativi/LEGGIMI.md) | Corpus **negativo** (A64 / TALO / Mach-O pre-firma; TALO in `negativi/talo/`) |
| [seedbc-v1.md](seedbc-v1.md) | Formato bytecode Seed (seedbc v1: magia, LE, versionato) |
| [seedbc-opcode.yml](seedbc-opcode.yml) | Lessico opcode seedbc v1 (id → mnemonico) |

SPEC bootstrap (algoritmi, non implementazione host):
[`../../../src/bootstrap/SPEC-assemblatore.md`](../../../src/bootstrap/SPEC-assemblatore.md),
[`../../../src/bootstrap/SPEC-collegatore.md`](../../../src/bootstrap/SPEC-collegatore.md),
[`../../../src/bootstrap/SPEC-seed-vm.md`](../../../src/bootstrap/SPEC-seed-vm.md).

Oracolo Mach-O (prova host, **non** `taleld`):
[`../../../strumenti/macho42-ref.py`](../../../strumenti/macho42-ref.py).
Vettore pre-firma riproducibile:

```bash
python3 strumenti/macho42-ref.py --no-sign \
  --out docs/normativa/vettori/exit42.macho.pre.bin
```

## Verifiche host (senza `TOOLCHAIN_READY`)

| Target | Script | Cosa controlla |
| --- | --- | --- |
| `make verifica-vettori` | [`verifica-vettori.py`](../../../strumenti/verifica-vettori.py) | Golden TALO/A64 + magic/`__text`/`entryoff` sul pre-firma |
| `make verifica-decode` | [`verifica-decode.py`](../../../strumenti/verifica-decode.py) | Encode↔decode A64 (catalogo + exit42) |
| `make verifica-talo` | [`verifica-talo.py`](../../../strumenti/verifica-talo.py) | Validatore TALO v1 + corpus `negativi/talo/` |
| `make verifica-negativi` | [`verifica-negativi.py`](../../../strumenti/verifica-negativi.py) | Corpus [`negativi/`](negativi/LEGGIMI.md) effettivamente rifiutato |
| `make verifica-onda-c` | [`seed-interprete.py`](../../../strumenti/seed-interprete.py) | Seed exit42 vs golden TALO/Mach-O |
| `make verifica-exit42-tale` | [`verifica-exit42-tale.py`](../../../strumenti/verifica-exit42-tale.py) | PNT-0016 canone + negativi `tale/` (≠ `talec`) |
| `make verifica-profili-f3-tale` | [`verifica-profili-f3-tale.py`](../../../strumenti/verifica-profili-f3-tale.py) | PNT-0017…0315: 299 canoni e 841 negativi F3a…F3km (≠ `talec`) |
| `make verifica-seed-lower` | [`seed-lower.py`](../../../strumenti/seed-lower.py) | `.seed` ≡ golden `*.seedbc.bin` (Onda D; ≠ prodotto) |

Nessuno di questi script è `talec`, `taleas` o `taleld`.

### Catena e2e (Onda D + C3)

```text
.seed --(verifica-seed-lower)--> ≡ .seedbc.bin
     --(seed-run-taleas/taleld)--> golden TALO/Mach-O / exit 42
```

Dettaglio: [`src/bootstrap/onda-d/LEGGIMI.md`](../../../src/bootstrap/onda-d/LEGGIMI.md).
Verifica coerenza golden (TALO/A64 + magic/`__text`/`entryoff` sul pre-firma):
[`../../../strumenti/verifica-vettori.py`](../../../strumenti/verifica-vettori.py)
(`make verifica-vettori`).

Binario F — `Taleld` Seed sul golden TALO ≡ Mach-O pre-firma + mappa:
`make prova-taleld-exit42`
([`prova-taleld-exit42.py`](../../../strumenti/prova-taleld-exit42.py);
oracolo Onda C, non prodotto `taleld`).
Firma ad hoc + esecuzione del pre-firma (stadio separato, **non** `taleld`):
[`firma-e-run-exit42.md`](firma-e-run-exit42.md) · `make prova-exit42-run`
(solo Darwin arm64; su Linux lo script SKIP / CI con
`if: runner.os == 'macOS' && runner.arch == 'ARM64'`).

## Prova taleas exit42 (oracolo Onda C)

Percorso documentato Binario E: sorgente A64 → `taleas.seed` via interprete
host → confronto bit-identico con `exit42.talo.bin`.

```bash
make prova-taleas-exit42
```

Dettaglio e SHA-256: [`../../../prove/taleas-exit42.md`](../../../prove/taleas-exit42.md).

**Classificazione:** oracolo Onda C (PNT-0010), **non** prodotto `taleas` in
TALE; **non** attiva `TOOLCHAIN_READY`. Per TALO+Mach-O insieme resta
`make verifica-onda-c`.
