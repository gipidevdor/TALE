# Firma ad hoc e esecuzione exit 42 (Binario G)

Procedura documentata per lo **stadio separato** firma → run su macOS Apple
Silicon, a partire da un Mach-O **pre-firma** (golden o prodotto dell’oracolo
Onda C). Norma: [PNT-0004](../proposte/PNT-0004-mach-o-minimo.md) §5.8;
[SPEC-collegatore](../../../src/bootstrap/SPEC-collegatore.md) Passo 8.

**Non** è certificazione del traguardo ufficiale. **Non** abilita
`.github/TOOLCHAIN_READY`. Oracolo/stadio host ≠ `taleld` (PNT-0005).

## Oracolo vs `taleld`

| Artefatto / comando | Ruolo |
| --- | --- |
| `taleld` (TALE, futuro prodotto) | Collegatore ufficiale TALO → Mach-O |
| `src/seed/taleld.seed` + `seed-interprete.py` | Algoritmo Seed + oracolo Onda C (byte vs golden) |
| `macho42-ref.py` / `make exit42-ref` | Genera Mach-O dall’oracolo Python, firma, esegue |
| **`prova-exit42-run.py` / `make prova-exit42-run`** | Firma + esegue un **pre-firma già esistente** |

`prova-exit42-run` non assembla né collega: solo `codesign -s -` e run.

## Prerequisiti

- Host: **macOS Darwin + arm64** (Apple Silicon).
- Artefatto pre-firma: di default
  [`exit42.macho.pre.bin`](exit42.macho.pre.bin) (20480 byte).
- Strumento di sistema: `codesign` (solo firma; vietato per assemblare/collegare).

Su Linux o architetture non arm64 lo script stampa `SKIP` ed esce 0.
In CI: eseguire solo con
`if: runner.os == 'macOS' && runner.arch == 'ARM64'`.

## Procedura

```bash
# 1) (opzionale) conferma golden / Onda C
make verifica-vettori
make verifica-onda-c

# 2) firma ad hoc + run + evidenze
make prova-exit42-run
# equivalente:
python3 strumenti/prova-exit42-run.py
```

Varianti:

```bash
# Mach-O pre da percorso esplicito
python3 strumenti/prova-exit42-run.py --macho docs/normativa/vettori/exit42.macho.pre.bin

# Prima riesegue l’oracolo Seed (bit-identità), poi firma/run sul golden
python3 strumenti/prova-exit42-run.py --from-onda-c
```

Passi interni:

1. Copia il pre-firma in `build/exit42-run`, bit esecuzione.
2. `codesign -s - --force build/exit42-run`.
3. Esegue il binario; atteso **exit status 42**.
4. Scrive `build/exit42-run.evidenza.txt` (hash SHA-256 pre/post, `codesign -dv`, exit).

Comando firma (stadio di sviluppo ammesso):

```text
codesign -s - --force <eseguibile>
```

## Evidenza di riferimento (host Darwin arm64)

Valori tipici sul golden corrente (riproducibili con `make prova-exit42-run`):

| Campo | Valore |
| --- | --- |
| SHA-256 pre-firma (`exit42.macho.pre.bin`) | `46c8ec584e935aa0ffdf97e32061591bd7cab22285339e24552dbb858aaa4679` |
| Size pre-firma | 20480 byte |
| Exit status | **42** |
| Firma | ad hoc (`Signature=adhoc`) |

Il SHA-256 **post-firma** cambia (codesign estende `__LINKEDIT` / blob): non è
golden normativo. Il determinismo resta sul pre-firma (PNT-0004 §5.9).

## Relazione con `make exit42-ref`

- `exit42-ref`: genera + firma + run (oracolo completo di layout).
- `prova-exit42-run`: valida il percorso **golden/Seed → firma → 42** usato
  dopo Onda C (Binario G), senza rigenerare il Mach-O.

Entrambi restano prove host, non prodotto TALE.
