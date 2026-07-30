# Changelog

Tutte le modifiche rilevanti a questo progetto sono documentate in questo file.

Il formato è basato su [Keep a Changelog](https://keepachangelog.com/it/1.1.0/),
e il progetto aderisce al [Versionamento Semantico](https://semver.org/lang/it/)
quando saranno rilasciati artefatti di toolchain.

## [Unreleased]

### Aggiunto

- Infrastruttura GitHub (workflow security, scorecard, release, issue forms).
- `CHANGELOG.md`, `CITATION.cff`, `REUSE.toml`, `Makefile`, `.github/SUPPORT.md`.
- PNT-0002…0004 (TALO / AArch64 / Mach-O minimi, Accettate).
- PNT-0005 (Bozza): strumenti della catena scritti in TALE.

### Cambiato

- Licenza del repository: da proprietaria a **BSD 3-Clause** (BSD-3-Clause).
- Scaffold C riclassificato sotto `prove/ospite/` (oracolo); `src/` riservato a TALE / bootstrap.

## [0.0.0] — 2026-07-30

### Aggiunto

- Fondazione documentale: PNT-0000 (processo) e PNT-0001 (documento fondativo).
- CI di validazione documentazione (`strumenti/valida-docs.sh`).
- Template issue/PR, SECURITY, CONTRIBUTING, CODE_OF_CONDUCT, Dependabot.

[Unreleased]: https://github.com/gpicchiarelli/TALE/compare/v0.0.0...HEAD
[0.0.0]: https://github.com/gpicchiarelli/TALE/releases/tag/v0.0.0
