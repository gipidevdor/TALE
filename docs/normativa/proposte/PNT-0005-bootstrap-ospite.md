---
pnt: 0005
titolo: "Linguaggio ospite per la costruzione iniziale (bootstrap)"
stato: Bozza
tipo: Standard
creata: 2026-07-30
aggiornata: 2026-07-30
autori:
  - Progetto TALE
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0002
  - 0003
  - 0004
---

# PNT-0005 — Linguaggio ospite per la costruzione iniziale (bootstrap)

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0005 |
| Titolo | Linguaggio ospite per la costruzione iniziale (bootstrap) |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Progetto TALE |
| Creata | 2026-07-30 |
| Aggiornata | 2026-07-30 |
| Discussione | — |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001, PNT-0002, PNT-0003, PNT-0004 |

## 2. Abstract

Questa proposta sceglie il **linguaggio ospite** con cui implementare la prima
generazione di `taleas` e `taleld` (e strumenti di prova correlati), in attesa
che la catena possa autocompilarsi in TALE (PNT-0001 §50.23 / roadmap §48).

## 3. Motivazione

### 3.1 Problema

PNT-0002–0004 sono Accettate e sbloccano il traguardo «eseguibile 42», ma senza
una lingua di implementazione esplicita ogni agente inventa uno stack diverso
(`src/` Rust vs C vs Python), rompendo CI e determinismo di processo.

### 3.2 Perché nella catena

La costruzione iniziale è parte della toolchain (PNT-0001 §50.23), non del
linguaggio utente. Deve essere temporanea, documentata e sostituibile.

## 4. Alternative considerate

| Alternativa | Motivo del rifiuto / rinvio |
| --- | --- |
| Scrivere subito `taleas`/`taleld` in TALE | Circolarità: il compilatore TALE non esiste. |
| C / C++ | Accoppiamento culturale alla toolchain che TALE vuole evitare; rischio dipendenza implicita da clang. |
| Solo script di prova Python senza strumenti nominati | Utile come oracolo, insufficiente come `taleas`/`taleld` produttivi. |
| Rust | Proposta adottata sotto: memory-safety, ecosistema binario, allineamento a `.gitignore` (Cargo). |

## 5. Specifica / soluzione

### 5.1 Decisione proposta

1. **Lingua ospite produttiva (Fase 1–4):** **Rust** (edizione stabile corrente al
   momento dell’accettazione), crate workspace sotto `src/` (layout da fissare
   all’accettazione: es. `taleas`, `taleld`, librerie condivise encoding AArch64 / TALO / Mach-O).
2. **Oracoli e prove di riferimento:** **Python 3** (stdlib) sotto `strumenti/`,
   ammessi **solo** come generatori/verificatori di prova (es. `macho42-ref.py`),
   **non** come sostituto di `taleld` in produzione.
3. **Dipendenze Rust:** minime; vietate crate che trascinano assemblatori/collegatori
   esterni nella catena di emissione. Ammesse crate per CLI/test/parsing se
   licenza compatibile con BSD-3-Clause.
4. **CI:** solo dopo `.github/TOOLCHAIN_READY` e job di build/test reali; niente
   placeholder che fingono il compilatore TALE.
5. **Firma ad hoc:** resta ammissibile come stadio esplicito `codesign` di sistema
   (PNT-0004 §5.8) finché non esiste firmatario TALE.

### 5.2 Fuori ambito

- Semantica del linguaggio TALE utente.
- Autocompilazione completa.
- Scelta definitiva del sistema di costruzione `talebuild`.

## 6. Proprietà

### 6.1 Garantite (se accettata)

- Una sola lingua ospite per `taleas`/`taleld` di bootstrap.
- Separazione chiara oracolo Python vs strumenti produttivi Rust.
- Percorso onesto verso il traguardo 42 senza violare PNT-0001 §27 sulla catena
  di assemblaggio/collegamento (niente `as`/`ld`/`clang` come produttori).

### 6.2 Non garantite

- Prestazioni del bootstrap.
- API Rust stabili oltre al traguardo 42.
- Permanenza di Rust dopo l’autocompilazione.

## 7. Verifica

1. Esiste workspace Rust che emette TALO conforme PNT-0002 e Mach-O conforme PNT-0004.
2. Pipeline: assembly minimo → `taleas` → TALO → `taleld` → (firma) → exit 42.
3. `strumenti/macho42-ref.py --run` resta allineato al payload PNT-0003 come oracolo.
4. CI docs continua a passare; CI toolchain attiva solo con `TOOLCHAIN_READY`.

## 8. Rischi e interazioni

- Rischio lock-in Rust: mitigato dichiarando esplicitamente il carattere temporaneo.
- Interazione con licenza BSD-3-Clause e REUSE per crate di terze parti.
- Interazione con path-filter CI (`src/**`, `Cargo.toml`).

## 9. Evoluzione

Quando il compilatore TALE sarà autosufficiente, questa PNT sarà **Sostituita**
da una PNT «costruzione in TALE» e il codice ospite deprecato o ristretto agli
oracoli.

## 10. Profili

Applicabile a tutti i profili di sviluppo della toolchain; i profili safety del
*linguaggio* TALE non dipendono da questa scelta.

## 11. Domande aperte

1. Layout esatto dei crate (`src/taleas` vs workspace `tools/`).
2. Edizione Rust e MSRV da congelare.
3. Se `taledis` / validatore TALO nascano nello stesso milestone del 42.

## 12. Riferimenti

- PNT-0001 §§27, 36, 48, 50.23
- PNT-0002, PNT-0003, PNT-0004
- `strumenti/macho42-ref.py` (oracolo)
- `.gitignore` (anticipazione Cargo)
