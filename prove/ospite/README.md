<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Prove ospite (non prodotto)

Materiale in **C99** (o altri linguaggi host) ammesso **solo** come:

- oracolo di confronto / prove temporanee di sviluppo;
- diagnostica e ispezione rispetto alle specifiche PNT-0002 / 0003 / 0004.

**Non** è l’implementazione ufficiale di `talec`, `taleas`, `taleld` né di altri strumenti della catena.

Vincolo normativo: [PNT-0005](../../docs/normativa/proposte/PNT-0005-bootstrap-ospite.md) (Bozza) e PNT-0001 §§26–27, §35–36, §49.28.

Il prodotto ufficiale vive sotto `src/` in TALE (dopo TALE-Seed) o come nucleo di bootstrap in codice macchina documentato — non qui.

## Layout

| Percorso | Ruolo |
| --- | --- |
| `fondazione/` | Interi little-endian, controlli overflow (oracolo) |
| `aarch64/` | Catalogo minimo + encode/decode (oracolo) |
| `talo/` | Intestazione TALO v1 (oracolo) |
| `macho/` | Stub preparazione Mach-O (oracolo) |
| `prove/` | Prove unitarie dell’oracolo |

Questi binari **non** sono artefatti di rilascio della catena TALE.
