# AGENTS.md — guida per agent Cursor

Questo repository è **TALE**: linguaggio di programmazione nativo italiano e
toolchain di compilazione autonoma (bersaglio previsto AArch64 / Mach-O).

## Prima di modificare

1. **Non distruggere documentazione esistente.** Esplora `docs/`, `NORMATIVA.md`,
   `documentazione/` e proposte PNT prima di riscrivere.
2. **Normativa:** le decisioni di linguaggio/toolchain passano da PNT.
   Entrata: [`docs/normativa/README.md`](docs/normativa/README.md).
   Processo: [`PNT-0000`](docs/normativa/proposte/PNT-0000-processo.md).
   Documento fondativo (Accettata / Fondativa): [`PNT-0001`](docs/normativa/proposte/PNT-0001-documento-fondativo.md).
   Materiali ChatGPT: [`docs/chatgpt/`](docs/chatgpt/LEGGIMI.md).
   Regola Cursor: [`.cursor/rules/tale-fondamenti.mdc`](.cursor/rules/tale-fondamenti.mdc).
3. **Non duplicare** il documento fondativo fuori da PNT-0001.
4. **Italiano** nei testi utente-facing; path GitHub standard in inglese
   sotto `.github/`.
5. **Licenza BSD-3-Clause** — non introdurre dipendenze con licenze
   incompatibili senza istruzione esplicita; non duplicare LICENSE.
6. **CI onesta** — non aggiungere job che fingono test del compilatore finché
   non esiste codice di **prodotto** sotto `src/` (TALE / bootstrap macchina).
   Vedi `.github/workflows/ci.yml`.
7. **Strumenti ufficiali in TALE** — `talec`, `taleas`, `taleld`, … come prodotto
   sono sorgente TALE (dopo TALE-Seed), non C/Zig/Rust. Vedi
   [PNT-0005](docs/normativa/proposte/PNT-0005-strumenti-in-tale.md) (Bozza).
   Host solo come oracolo in `prove/ospite/`. Non espandere scaffold ospite
   come implementazione ufficiale.

## Struttura rilevante

| Percorso | Ruolo |
| --- | --- |
| `docs/normativa/` | PNT, template, indice (PNT-0001 = documento fondativo) |
| `docs/chatgpt/` | Istruzioni e guida per il progetto ChatGPT |
| `documentazione/fondativi/` | Puntatore al fondativo (canone = PNT-0001) |
| `.github/` | CI, template issue/PR, Dependabot, CODEOWNERS |
| `src/` | Prodotto ufficiale (TALE / bootstrap macchina); non ospite |
| `prove/ospite/` | Oracoli host temporanei (non rilascio) |
| `strumenti/` | Script di supporto (`valida-docs`, `agent-check`) |
| `docs/agentic/` | Playbook operativi per agent |
| `.cursor/` | Rules, skills e hooks Cursor |

## Commit e remote

Commit solo se richiesto dall’utente. Non force-push su `main`. Non aggiornare
la git config globale. Repository GitHub: **privato**
([gpicchiarelli/TALE](https://github.com/gpicchiarelli/TALE)).
