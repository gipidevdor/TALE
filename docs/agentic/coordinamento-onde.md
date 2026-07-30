# Coordinamento onde parallele — freeze map

Regole anti-collisione tra chat/agent che lavorano in parallelo sulla roadmap
TALE (Onda B, PNT-0007/hero, binari A–D, Onda C). Prima di aprire PR su path
«caldi», sincronizzare con la chat owner o attendere il merge della loro onda.

## Path in freeze (non modificare senza sync)

| Path / pattern | Motivo |
| --- | --- |
| `src/seed/**` | Onda B / Seed — sorgenti ufficiali |
| `src/bootstrap/nucleo/**` | Onda B — nuclei macchina (writer / encode) |
| `docs/assets/tale-hero.*` | Asset hero — ownership dedicata |
| `docs/normativa/proposte/PNT-0007*` | PNT-0007 in corso — non riscrivere il body |

## Owner chat

| Ambito | Chat (id) |
| --- | --- |
| Onda B / Seed | `e4c074d6` |
| PNT-0007 / hero | `004afb6e` |

## Terminologia

Usare **piattaforma** (non «bersaglio») per architettura / formato eseguibile.
Allineato a PNT-0001 e alle regole agentic del repository.

## Binari A–D — path consentiti (senza sync owner)

Lavoro parallelo ammesso su path disgiunti dai freeze:

| Binario | Ambito tipico |
| --- | --- |
| A | `docs/normativa/vettori/` (decode/roundtrip A64), `strumenti/verifica-*` |
| B | validatore TALO; corpus malformati in `vettori/negativi/talo/` |
| C | prove negative A64/Mach-O + oracolo≠`taleld` (`prove/`, LEGGIMI, `make verifica-negativi`) |
| B∩C | TALO malformati **solo** sotto `docs/normativa/vettori/negativi/talo/` |
| D | PNT nuove (`PNT-0008` e successive), INDICE; non toccare body PNT-0007 |

## Post–Onda C — binari E–G (path tipici)

| Binario | Ambito tipico |
| --- | --- |
| E | `prove/taleas-exit42.md`, `strumenti/prova-taleas-exit42.py`, Makefile; docs vettori/onda-c (solo note) |
| F | prove `taleld` vs golden Mach-O pre-firma |
| G | firma/caricamento macOS + evidenze exit 42 |

Oracoli e script di verifica host restano consentiti; non sono `taleas`/`taleld`
(PNT-0005). Marker `.github/TOOLCHAIN_READY` solo con prodotto reale.

## Post–Onda C — Binario G (path tipici)

| Ambito | Path |
| --- | --- |
| Firma + run exit 42 | `strumenti/prova-exit42-run.py`, `make prova-exit42-run` |
| Procedura / evidenze | `docs/normativa/vettori/firma-e-run-exit42.md` |
| CI | solo `macos-align` con `runner.os == 'macOS' && runner.arch == 'ARM64'` |

Non toccare path in freeze; non dichiarare certificazione né `TOOLCHAIN_READY`.
