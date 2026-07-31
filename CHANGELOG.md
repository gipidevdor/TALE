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

- Onda F3l: [PNT-0028](docs/normativa/proposte/PNT-0028-sottoinsieme-talec-f3l-due-sia-catena.md)
  Accettata; `AnalizzaTale` due `sia` + catena a tre operandi; prove in
  `prova-talec-exit42`. FILE_CAP: host `AbbassaFixtureTalec`; skip VM
  `abbassa-talec` oltre 64 KiB. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/51
- Onda F3l-0/1: [PNT-0028](docs/normativa/proposte/PNT-0028-sottoinsieme-talec-f3l-due-sia-catena.md)
  Bozza (due `sia` + catena a tre operandi); vettori `exit42-due-sia-catena` +
  `make verifica-f3l-tale`; [#51](https://github.com/gpicchiarelli/TALE/issues/51).
  Niente F3l in `talec.seed` (gate Accettazione).
- Onda F3k: [PNT-0027](docs/normativa/proposte/PNT-0027-sottoinsieme-talec-f3k-catena.md)
  Accettata; `AnalizzaTale` un `sia` + catena a tre operandi; prove in
  `prova-talec-exit42`. FILE_CAP: host `AbbassaFixtureTalec`; skip VM
  `abbassa-talec` oltre 64 KiB. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/50
- Onda F3k-0/1: [PNT-0027](docs/normativa/proposte/PNT-0027-sottoinsieme-talec-f3k-catena.md)
  Bozza (un `sia` + catena a tre operandi); vettori `exit42-sia-catena` +
  `make verifica-f3k-tale`; [#50](https://github.com/gpicchiarelli/TALE/issues/50).
  Niente F3k in `talec.seed` (gate Accettazione).
- Onda F3j: [PNT-0026](docs/normativa/proposte/PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md)
  Accettata; `AnalizzaTale` tre `sia` + misto nome/letterale; prove in
  `prova-talec-exit42`. FILE_CAP: host `AbbassaFixtureTalec`; skip VM
  `abbassa-talec` oltre 64 KiB. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/49
- Onda F3j-0/1: [PNT-0026](docs/normativa/proposte/PNT-0026-sottoinsieme-talec-f3j-tre-sia-misto.md)
  Bozza (tre `sia` + nome/letterale e OP); vettori `exit42-tre-sia-piu-lit` +
  `make verifica-f3j-tale`; [#49](https://github.com/gpicchiarelli/TALE/issues/49).
  Niente F3j in `talec.seed` (gate Accettazione).
- Onda F3i: [PNT-0025](docs/normativa/proposte/PNT-0025-sottoinsieme-talec-f3i-due-sia-misto.md)
  Accettata; `AnalizzaTale` due `sia` + misto nome/letterale; prove in
  `prova-talec-exit42`. FILE_CAP: host `AbbassaFixtureTalec`; skip VM
  `abbassa-talec` oltre 64 KiB. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/48
- Onda F3i-0/1: [PNT-0025](docs/normativa/proposte/PNT-0025-sottoinsieme-talec-f3i-due-sia-misto.md)
  Bozza (due `sia` + nome/letterale e OP); vettori `exit42-due-sia-piu-lit` +
  `make verifica-f3i-tale`; [#48](https://github.com/gpicchiarelli/TALE/issues/48).
  Niente F3i in `talec.seed` (gate Accettazione).
- Onda F3h: [PNT-0024](docs/normativa/proposte/PNT-0024-sottoinsieme-talec-f3h-sia-misto.md)
  Accettata; `AnalizzaTale` un `sia` + misto nome/letterale; prove in
  `prova-talec-exit42`. FILE_CAP: host `AbbassaFixtureTalec`; skip VM
  `abbassa-talec` oltre 64 KiB. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/47
- Onda F3h-0/1: [PNT-0024](docs/normativa/proposte/PNT-0024-sottoinsieme-talec-f3h-sia-misto.md)
  Bozza (un `sia` + nome/letterale e OP); vettori `exit42-sia-piu-lit` +
  `make verifica-f3h-tale`; [#47](https://github.com/gpicchiarelli/TALE/issues/47).
  Niente F3h in `talec.seed` (gate Accettazione).
- Onda F3g: [PNT-0023](docs/normativa/proposte/PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md)
  Accettata; `AnalizzaTale` tre `sia` + `più`/`meno`/`per`; prove in
  `prova-talec-exit42`. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/46
- Onda F3g-0/1: [PNT-0023](docs/normativa/proposte/PNT-0023-sottoinsieme-talec-f3g-tre-sia-ops.md)
  Bozza (tre `sia` + `più`/`meno`/`per`); vettori `exit42-tre-sia-piu` +
  `make verifica-f3g-tale`; [#46](https://github.com/gpicchiarelli/TALE/issues/46).
  Niente F3g in `talec.seed` (gate Accettazione).
- Onda F3f: [PNT-0022](docs/normativa/proposte/PNT-0022-sottoinsieme-talec-f3f-tre-sia.md)
  Accettata; `AnalizzaTale` tre `sia` + `restituisce` su nome; prove in
  `prova-talec-exit42`. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/45
- Onda F3f-0/1: [PNT-0022](docs/normativa/proposte/PNT-0022-sottoinsieme-talec-f3f-tre-sia.md)
  Bozza (tre `sia` + `restituisce` su nome); vettori `exit42-tre-sia` +
  `make verifica-f3f-tale`; [#45](https://github.com/gpicchiarelli/TALE/issues/45).
  Niente F3f in `talec.seed` (gate Accettazione).
- Onda F3e: [PNT-0021](docs/normativa/proposte/PNT-0021-sottoinsieme-talec-f3e-per.md)
  Accettata; `AnalizzaTale` `restituisce a per b`; prove in
  `prova-talec-exit42`. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/44
- Onda F3e-0/1: [PNT-0021](docs/normativa/proposte/PNT-0021-sottoinsieme-talec-f3e-per.md)
  Bozza (`restituisce a per b`); vettori `exit42-per` + `make verifica-f3e-tale`;
  [#44](https://github.com/gpicchiarelli/TALE/issues/44). Niente F3e in
  `talec.seed` (gate Accettazione).
- Onda F3d: [PNT-0020](docs/normativa/proposte/PNT-0020-sottoinsieme-talec-f3d-meno.md)
  Accettata; `AnalizzaTale` `restituisce a meno b`; prove in
  `prova-talec-exit42`. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/43
- Onda F3d-0/1: [PNT-0020](docs/normativa/proposte/PNT-0020-sottoinsieme-talec-f3d-meno.md)
  Bozza (`restituisce a meno b`); vettori `exit42-meno` + `make verifica-f3d-tale`;
  [#43](https://github.com/gpicchiarelli/TALE/issues/43). Niente F3d in
  `talec.seed` (gate Accettazione).
- Onda F3c: [PNT-0019](docs/normativa/proposte/PNT-0019-sottoinsieme-talec-f3c-piu.md)
  Accettata; `AnalizzaTale` `restituisce a più b` (UTF-8); prove in
  `prova-talec-exit42`. Emit profilo 3/4 solo via fixture dedicate (FILE_CAP
  64KiB). Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/42
- Onda F3c-0/1: [PNT-0019](docs/normativa/proposte/PNT-0019-sottoinsieme-talec-f3c-piu.md)
  Bozza (`restituisce a più b`); vettori `exit42-piu` + `make verifica-f3c-tale`;
  [#42](https://github.com/gpicchiarelli/TALE/issues/42). Niente F3c in
  `talec.seed` (gate Accettazione).
- Onda F3b: [PNT-0018](docs/normativa/proposte/PNT-0018-sottoinsieme-talec-f3b-due-sia.md)
  Accettata; `AnalizzaTale` due `sia` + SEMANTICA-003 (1007);
  `make verifica-f3b-tale`; prove in `prova-talec-exit42`. Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/41
- Onda F3b-0/1: [PNT-0018](docs/normativa/proposte/PNT-0018-sottoinsieme-talec-f3b-due-sia.md)
  Bozza (due `sia`); vettori `exit42-due-sia` + `make verifica-f3b-tale`;
  [#41](https://github.com/gpicchiarelli/TALE/issues/41). Niente F3b in
  `talec.seed` (gate Accettazione). Prove F3a: TalecCodice/TalecTalo su sia.
- strumenti: `talenorma` ospite (PNT-0015 §5.5) — frontmatter ↔ INDICE,
  stati/tipi, `richiede`/`sostituisce`, template su Bozza/In discussione;
  `make talenorma`; incluso in `docs-check`. Non approva PNT.
- docs(normativa): Accetta PNT-0015 (governo incrementale); template/playbook
  con `grado` e stato attuativo opzionali; chiude
  https://github.com/gpicchiarelli/TALE/issues/36. PNT-0000 resta canone di
  ciclo di vita (`sostituisce: null`).
- Onda E6 / F post: profilo-4 `Abbassa` su `TaleldExit42` → ≡
  `taleld-strutturato.seedbc` (fixture; C2 `Taleld` invariato). Host:
  `verifica-abbassa-host`. Nessun bump C2 flattened.
- Onda F3a: [PNT-0017](docs/normativa/proposte/PNT-0017-sottoinsieme-talec-f3-sia.md)
  Accettata; `AnalizzaTale`/`Talec` su `exit42-sia.tale.txt`; diagnostiche
  SEMANTICA-002/SINTASSI-002. Nessun bump C2 flattened.
  https://github.com/gpicchiarelli/TALE/issues/40
- Onda F3-1: vettori `exit42-sia.tale.txt` + negativi F3a;
  `make verifica-f3a-tale` (oracolo documentale PNT-0017; ≠ talec).
  https://github.com/gpicchiarelli/TALE/issues/40
- Onda F2b-13: `DiagnosticaTale` in `talec.seed` (codici PNT-0016 §5.7
  `TALE-E-TALEC-*`); prove host. Nessun bump C2 flattened.
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-12: CI `make verifica-onda-f-host` (Ubuntu/macOS) e
  `verifica-onda-f-vm` + `verifica-seed-lower-prodotto` (macOS arm64).
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-11: fixture `AbbassaFixtureTaleldStrutturato` in `abbassa.seed`
  (`abbassa-taleld-strutturato.seedbc`; `make verifica-seed-lower-taleld-strutturato`).
  Embed: `genera-abbassa-fixture-embed.py`. Nessun bump C2 taleld flattened.
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-10: `make prova-talec-e2e-vm` — catena exit42 solo seed-vm
  (talec → A64, talec-talo → TALO, taleld-strutturato → Mach-O + run 42).
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-9: `TaleldExit42` + `taleld-strutturato.seedbc` (`make
  seed-run-taleld-strutturato` ≡ macho canone). Affianca C2 flattened
  (invariato). https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-8: emit strutturato solo routine raggiungibili; profilo-3 `talec` in
  `abbassa.seed` (`AbbassaFixtureTalec` / `EmettiSeedbcTalecCanone`); rimosso
  `abbassa-talec.seed` dedicato. Nessun bump C2 taleas/taleld flattened.
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-7: fixture `abbassa-talec` (`AbbassaFixtureTalec` ≡ `talec.seedbc`);
  `make verifica-seed-lower-talec` / `verifica-talec-seedbc`. Nessun bump C2
  taleas/taleld. https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-6: `TalecTaloExit42` + `talec-talo.seedbc` (`make seed-run-talec-talo`,
  `prova-talec-talo-catena-vm`: VM→TALO→host Taleld ≡ golden, senza taleas).
  SPEC Passo 2: nota profilo F2 host N∈0…255. Nessun bump C2 taleld.
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-5: `taleld.seed` valida CRC + CODICE uscita N∈0…255 e emette
  Mach-O con payload estratto (N=42 ≡ golden; N=0 host-ok). Nessun bump C2
  `taleld.seedbc`. https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-4: CRC-32/ISO-HDLC in Seed + `TalecTalo` (TALO v1 per N∈0…255;
  N=42 ≡ golden; N=0 CRC host-ok). Nessun bump C2.
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-3: `TalecCodice` (CODICE A64 per N∈0…255) +
  `make prova-talec-catena-vm` (VM talec → taleas/taleld ≡ golden).
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-2: `AnalizzaTale` LL(1) in `talec.seed` (scarto/commenti,
  `restituisce N.`, 0…255); emissione A64 testo solo per N=42; seedbc
  rigenerato; https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-1: `talec.seedbc` strutturato + `make seed-run-talec` (VM ≡
  `exit42.a64.txt`); emit `--talec --write`. Tracking:
  https://github.com/gpicchiarelli/TALE/issues/39
- Onda F2b-0: [`src/seed/talec.seed`](src/seed/talec.seed) — `.tale` canone →
  A64; `make prova-talec-exit42` (catena host Talec→Taleas→Taleld ≡ golden;
  ≠ bump C2). Tracking:
  https://github.com/gpicchiarelli/TALE/issues/39
- PNT-0016 **Accettata** (`restituisce 42.`; 0…255; commenti `;`); oracolo
  `make verifica-exit42-tale`; F2b [#39](https://github.com/gpicchiarelli/TALE/issues/39).
  Discussione: https://github.com/gpicchiarelli/TALE/issues/38
- PNT-0013 **Accettata** (perimetro `talec` / Fase 6; §5.5–§5.6).
  Discussione: https://github.com/gpicchiarelli/TALE/issues/33
- PNT-0012 **Accettata** (affiancamento `abbassa*`; C2 flattened invariati;
  §5.6). Discussione: https://github.com/gpicchiarelli/TALE/issues/24
- Onda E4/E5 (chiusa): `abbassa` su host e seed-vm (taleas+taleld);
  https://github.com/gpicchiarelli/TALE/issues/21
- Onda F: guida [`src/bootstrap/onda-f/LEGGIMI.md`](src/bootstrap/onda-f/LEGGIMI.md).
- Rationale estetico artwork (`docs/assets/RATIONALE-ESTETICA.md`): dal hero
  al bundle (palette, punto blu, frontespizio tipografico, criteri di
  accettazione per nuove superfici).
- Slice 3 (pre-compilatore): encode catalogo A64 oltre exit42 in
  `taleas.seed` (`EncodeMovk64`, `EncodeRet`, verifiche MOVZ-P3/MOVK/RET);
  `make prova-taleas-catalogo` (host). Nessun bump golden C2 / `TaleasExit42`
  invariato. Tracking: https://github.com/gpicchiarelli/TALE/issues/21
- Bundle artwork manifesto (`docs/assets/`): lastre `tale-og` (1200×630),
  `tale-square` (1080×1080), `tale-banner` (1500×500), `tale-mark` (512×512)
  nello stile hero cream/Georgia; `strumenti/rasterizza-hero.py` genera tutto
  il bundle PNG (opzione `--skip-hero`).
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
