# Coordinamento onde parallele — freeze map

Regole anti-collisione tra chat/agent che lavorano in parallelo sulla roadmap
TALE (Onda C3 Seed VM, artefatti C2, hero, body PNT-0007). Prima di aprire PR
su path «caldi», sincronizzare con l’owner dell’ambito o attendere il merge
della loro onda.

## Path in freeze (non modificare senza sync)

| Path / pattern | Motivo |
| --- | --- |
| `src/seed/*.seed` | Sorgenti ufficiali Seed — freeze in lettura per C3a/b |
| `src/seed/*.seedbc.*` | Artefatti C2 seedbc — input read-only per C3a/b |
| `src/bootstrap/nucleo/seed-vm*` | **C3** — VM opcode / words / Mach-O pre |
| `src/bootstrap/nucleo/**` (altri file) | Nuclei writer/encode (post–Onda B) — sync prima di toccare |
| `docs/assets/tale-hero.*` | Asset hero — ownership dedicata |
| `docs/normativa/proposte/PNT-0007*` | PNT-0007 Accettata — non riscrivere il body |

## Owner di ambito (Onda C3)

Prevale questa tabella (branch + path). Gli id chat storici **non** sono
l’unica verità: aggiornare qui a ogni cambio di freeze.

| Ambito | Branch | Path consentiti |
| --- | --- | --- |
| **C3a** Interprete opcode | `onda-c-c3a-opcode` | `src/bootstrap/nucleo/seed-vm.a64.txt`, `seed-vm.words.hex`, sezioni VM in `nucleo/LEGGIMI.md` |
| **C3b** Mach-O seed-vm | `onda-c-c3b-vmmacho` | `seed-vm.macho.pre.bin` / `.hex`, packaging in `nucleo/LEGGIMI.md` |
| **C3f** Housekeeping | `onda-c-c3f-docs` | `CHANGELOG.md`, `AGENTS.md`, note issue #8 / puntatori docs (non body PNT-0007) |
| **Integrazione** C3c–e | `onda-c-c3-integrazione` | smoke in `strumenti/` + `Makefile`, CI (`.github/workflows/ci.yml`); marker `TOOLCHAIN_READY` solo se C3c∧C3d OK |

Durante l’onda parallela: non modificare `src/seed/*.seed` né body `PNT-0007*`.
Artefatti `src/seed/*.seedbc.*` restano read-only per C3a/b.

## Terminologia

Usare **piattaforma** (non «bersaglio») per architettura / formato eseguibile.
Allineato a PNT-0001 e alle regole agentic del repository.

## Binari A–D — path consentiti (senza sync owner C3)

Lavoro parallelo ammesso su path disgiunti dai freeze C3:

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

Non toccare path in freeze; non dichiarare certificazione né `TOOLCHAIN_READY`
finché C3c∧C3d non sono verdi su Apple Silicon.
