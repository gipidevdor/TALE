# Changelog

Tutte le modifiche rilevanti a questo progetto sono documentate in questo file.

Il formato è basato su [Keep a Changelog](https://keepachangelog.com/it/1.1.0/),
e il progetto aderisce al [Versionamento Semantico](https://semver.org/lang/it/)
quando saranno rilasciati artefatti di toolchain.

## [Unreleased]

### Aggiunto

- Corpus negativo Fase 1: `verifica-negativi` allineato a `talo/manifesto.yml`
  (16 casi TALO via `valida_talo`); vettori Mach-O `senza-lc-main` e
  `sizeofcmds-oltre`. Nessun bump golden Seed / path freeze Onda E.

- Onda F0 (norma): PNT-0013 Bozza — perimetro primo `talec` / Fase 6;
  discussione https://github.com/gpicchiarelli/TALE/issues/33 (nessun codice
  compilatore).
- Slice 3 (pre-compilatore): encode catalogo A64 oltre exit42 in
  `taleas.seed` (`EncodeMovk64`, `EncodeRet`, verifiche MOVZ-P3/MOVK/RET);
  `make prova-taleas-catalogo` (host). Nessun bump golden C2 / `TaleasExit42`
  invariato. Tracking: https://github.com/gpicchiarelli/TALE/issues/21
- Bundle artwork manifesto (`docs/assets/`): lastre `tale-og` (1200×630),
  `tale-square` (1080×1080), `tale-banner` (1500×500), `tale-mark` (512×512)
  nello stile hero cream/Georgia; `strumenti/rasterizza-hero.py` genera tutto
  il bundle PNG (opzione `--skip-hero`).
- Onda E4/E5 (parziale): `abbassa.seedbc.*` strutturato (PNT-0012 Bozza WIP) +
  `make verifica-seed-lower-prodotto` = abbassa su seed-vm ≡ golden taleas;
  oracolo `seed-emit-strutturato.py`; hex E2 → `verifica-seed-lower-hex-e2`.
  Gap: `taleld` via abbassa. Tracking: https://github.com/gpicchiarelli/TALE/issues/21
- Onda E2 (lower prodotto spike): nuclei `seed-lower-taleas` /
  `seed-lower-taleld` in `src/bootstrap/nucleo/` (hex/AArch64; emissione
  flattened SPEC-seed-lower §5 ≡ golden C2); target
  `make verifica-seed-lower-hex-e2` (macOS arm64; ≠ oracolo D; path deprecato).
  Tracking: https://github.com/gpicchiarelli/TALE/issues/21
- Seed VM (Onda C): PNT-0007, seedbc, `SPEC-seed-vm`, `make verifica-seedbc`,
  `seed-vm` Mach-O, smoke `seed-run-taleas` / `seed-run-taleld`.
  Tracking: https://github.com/gpicchiarelli/TALE/issues/8
- Marker `.github/TOOLCHAIN_READY` (smoke VM verdi su Apple Silicon: TALO 177 B + Mach-O pre + exit 42).
- Onda D (lower Seed): PNT-0008/0009 Accettate; `SPEC-seed-lower.md`;
  oracolo `strumenti/seed-lower.py` + `make verifica-seed-lower` (byte-identico
  ai golden seedbc; ≠ prodotto); CI Docs Ubuntu/macOS; catena e2e
  `.seed → ≡ .seedbc.bin → seed-run-* / exit 42`. Tracking:
  https://github.com/gpicchiarelli/TALE/issues/10
- PNT-0011 (Bozza): concorrenza strutturata di compiti con determinismo osservabile (§50.15).
- Regola Cursor `agent-entrypoint` e `make agent-check` rafforzato (mappa ingresso / drift).
- Infrastruttura GitHub (workflow security, scorecard, release, issue forms).
- `CHANGELOG.md`, `CITATION.cff`, `REUSE.toml`, `Makefile`, `.github/SUPPORT.md`.
- PNT-0002…0004 (TALO / AArch64 / Mach-O minimi, Accettate).
- PNT-0005 (Accettata): strumenti della catena scritti in TALE; discussione [#4](https://github.com/gpicchiarelli/TALE/issues/4) chiusa.
- PNT-0006 (Accettata): TALE-Seed; discussione [#5](https://github.com/gpicchiarelli/TALE/issues/5) chiusa.
- Vettori golden TALO/A64 + `src/bootstrap/` + `make verifica-vettori` / `make exit42-ref`.
- Ambiente agentic (`docs/agentic/`, skills, hooks, `make agent-check`).
- Onda B (Seed + nuclei macchina): sorgenti `src/seed/` (`.seed`), nuclei writer/encode in `src/bootstrap/nucleo/`, lessico/verifica Seed (`make verifica-seed`) — senza `TOOLCHAIN_READY`.
- Onda C (PNT-0010 Accettata): interprete Seed host `strumenti/seed-interprete.py` + `make verifica-onda-c` (oracolo; byte-identico ai golden TALO/Mach-O pre); `TOOLCHAIN_READY` ancora non attivato.
- Binario A: `make verifica-decode` — encode↔decode A64 minimo (catalogo + exit42), CI.
- Binario B: `make verifica-talo` — validatore TALO v1 + corpus `negativi/talo/`.
- Binario C: `make verifica-negativi` — corpus negativo A64/TALO/Mach-O.
- Binario D: bozze PNT-0008 (grammatica LL(1) Seed) e PNT-0009 (forma moduli Seed).
- Binario E/F: `make prova-taleas-exit42` / `make prova-taleld-exit42` (oracoli Onda C vs golden).
- Binario G: `make prova-exit42-run` — firma ad hoc + run Mach-O pre (solo Darwin arm64).

### Cambiato

- Lessico Seed v1: `routine` / `->` sostituiti da `procedura` / `restituisce` (PNT-0006, `.seed`, interprete).
- Corpus TALO negativo unificato sotto `docs/normativa/vettori/negativi/talo/` (rimosso `talo-negativi/`).
- Nota Onda C precedente («prossimo passo») sostituita dall’implementazione oracolo sopra.
- Terminologia normativa: «bersaglio» sostituito da «piattaforma» (PNT-0001 e documenti correlati); in PNT-0002 i campi di rilocazione usano «destinazione».
- Licenza del repository: da proprietaria a **BSD 3-Clause** (BSD-3-Clause).
- `src/` riservato a prodotto TALE / bootstrap macchina (PNT-0005); niente toolchain C parallela.
- `src/README.md` e `AGENTS.md`: puntatori a Seed Accettata, `src/seed/`, `src/bootstrap/nucleo/`.

## [0.0.0] — 2026-07-30

### Aggiunto

- Onda E4/E5 (parziale): `abbassa.seedbc.*` strutturato (PNT-0012 Bozza WIP) +
  `make verifica-seed-lower-prodotto` = abbassa su seed-vm ≡ golden taleas;
  oracolo `seed-emit-strutturato.py`; hex E2 → `verifica-seed-lower-hex-e2`.
  Gap: `taleld` via abbassa. Tracking: https://github.com/gpicchiarelli/TALE/issues/21
- Fondazione documentale: PNT-0000 (processo) e PNT-0001 (documento fondativo).
- CI di validazione documentazione (`strumenti/valida-docs.sh`).
- Template issue/PR, SECURITY, CONTRIBUTING, CODE_OF_CONDUCT, Dependabot.

[Unreleased]: https://github.com/gpicchiarelli/TALE/compare/v0.0.0...HEAD
[0.0.0]: https://github.com/gpicchiarelli/TALE/releases/tag/v0.0.0
