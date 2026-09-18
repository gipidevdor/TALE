# Changelog

Tutte le modifiche rilevanti a TALE sono documentate in questo file.

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.1.0/).
Il progetto adotterà il [Versionamento Semantico](https://semver.org/lang/it/)
quando pubblicherà artefatti versionati della catena degli strumenti; la
[politica di rilascio](docs/RELEASE.md) descrive come.

## [Unreleased]

### Aggiunto

- **Comando unificato del compilatore (candidato).** Un solo comando,
  `talec sorgente.tale -o programma` o `make compila SORGENTE=… USCITA=…`,
  riceve da uno a quattro file `.tale` e produce un Mach-O eseguibile senza
  selettore di profilo. La forma minima sufficiente è scelta da stadi Seed;
  PNT-0412…0479 restano **Bozze** e non modificano il canone Accettato.
- **Catena semantica candidata**: TALE-0 semantica (T0Z1) e RI generale a
  blocchi (RIG1) prodotte e abbassate negli stadi Seed, con diagnostiche
  strutturate TRG1 (PNT-0359…0411, Bozze).
- **Nucleo di controllo** nel profilo `talec-funzioni*`: procedure intere,
  legami locali immutabili, selezione, controllo, iterazione limitata, coppia,
  vettore compatto, possesso nel frame e prestiti immutabili (PNT-0318…0328,
  Accettate).
- **Moduli e collegamento separato**: TALI v1, TALO separati, pacchetti TALP v1
  e v2, grafo derivato dai metadati e piano topologico fino a cinque oggetti
  (PNT-0329…0349, Accettate).
- **RIM1**: rappresentazione intermedia minima tipizzata, sequenze e viste
  byte, ingresso esterno della parte posteriore e diagnostica TRD1
  (PNT-0350…0358, Accettate).
- Repertorio terminologico in `docs/terminologia/` e controllo automatico
  `make verifica-terminologia`, incluso in `make docs-check`.
- Panoramica tematica delle PNT (`docs/normativa/PANORAMICA.md`) e criterio di
  granularità normativa (PNT-0316, Accettata).
- Corpus negativo Fase 1 per TALO e Mach-O, incluso il controllo dei casi
  `senza-lc-main` e `sizeofcmds-oltre`.
- Verifica prodotto Onda F completa: `talec` → `taleas` → `taleld` → Mach-O
  pre-firma, firma ad hoc ed esecuzione con uscita 42.
- Automazione GitHub: CodeQL (Python e GitHub Actions), Dependency Review,
  OpenSSF Scorecard e Dependabot per le azioni GitHub.

### Modificato

- Riorganizzata la documentazione attorno a responsabilità esplicite: visione
  e stato in `docs/progetto/`, descrizione informativa del linguaggio in
  `docs/linguaggio/`, canone e processo in `docs/normativa/`. I percorsi storici
  restano disponibili, ma sono dichiarati ausiliari.
- Riscritti gli ingressi principali con italiano corrente e una distinzione
  sistematica fra visione, norma, attuazione ed evidenza. Il `README.md` è
  ridotto a orientamento e rinvia a `docs/progetto/STATO.md` per il dettaglio.
- Riallineati modelli di questione e di richiesta di integrazione, supporto,
  sicurezza, citazione e politica di rilascio allo stato effettivo del
  deposito (esistenza di `src/`, controlli disponibili, deposito privato).
- Consolidato `talec.seed`: i rami specifici F3 sono sostituiti da un solo
  analizzatore LL(1) per F2/F3a…F3km, con PNT-0317 come testa vigente del
  profilo aritmetico (PNT-0315 Sostituita). Il comportamento normativo resta
  quello delle PNT-0016…0314: zero–tre binding, uno–74 operandi,
  `più`/`meno`/`per` e diagnostiche 1001…1007.
- Consolidati i 299 oracoli F3 in `verifica-profili-f3-tale.py`. Gli obiettivi
  storici `make verifica-f3X-tale` restano disponibili tramite una regola
  parametrica; l’aggregato controlla 299 canoni e 841 negativi.
- Ridotto il `Makefile` eliminando elenchi e ricette F3 duplicati; aggiornati
  l’aiuto e l’aggregato `verifica-onda-f-host`.
- Rigenerati gli artefatti strutturati dopo il consolidamento: `talec`,
  `talec-talo` e `abbassa-talec` rientrano nel limite di 65.536 byte, quindi
  `verifica-seed-lower-talec` esegue il confronto VM completo.

### Stato normativo e delle onde

- Indice PNT: 480 proposte. PNT-0000…0010, 0012, 0013, 0015…0314 e 0316…0358
  sono **Accettate**; PNT-0001 è Fondativa; PNT-0315 è Sostituita da PNT-0317.
- PNT-0011 (concorrenza), PNT-0014 (ottimizzazione) e PNT-0359…0479 (nucleo
  semantico, RIG1 e comando unificato) sono **Bozze** e non sono trattate come
  canone.
- Onda C3 chiusa: macchina Seed e prova minima del prodotto.
- Onda D chiusa: grammatica, forma dei moduli, specifica e oracolo di abbassamento.
- Onda E chiusa: `abbassa` prodotto sulla Seed VM; percorso esadecimale E2
  deprecato come primario.
- Onda F attuata fino a F3km per il profilo aritmetico, oltre al nucleo di
  controllo, ai moduli e a RIM1. Un incremento successivo del canone richiede
  una nuova PNT; non viene anticipato nel codice o nella roadmap.

### Evidenze principali

- `make docs-check`
- `make agent-check`
- `make verifica-onda-f-host`
- `make verifica-onda-f-vm` su macOS Apple Silicon

Gli script Python sotto `strumenti/` sono oracoli di sviluppo e bootstrap:
non sostituiscono gli strumenti ufficiali Seed definiti da PNT-0005.

## Cronologia sintetica

| Incremento | Esito |
| --- | --- |
| Bootstrap esadecimale e writer minimi | Formati TALO, AArch64 e Mach-O fissati dalle PNT-0002…0004 |
| Onda B | Algoritmi ufficiali `taleas`/`taleld` in TALE-Seed e nuclei macchina |
| Onda C | Interprete di prova nell’ambiente ospite, seedbc v1 e macchina Seed del prodotto |
| Onda D | Lower Seed normato e oracolo byte-identico |
| Onda E | Lower strutturato `abbassa` eseguito dalla Seed VM |
| Onda F2 | Primo `talec`, diagnostiche e catena exit42 |
| Onda F3a…F3km | Estensioni aritmetiche e catene fino a 74 operandi, tutte Accettate |
| Consolidamento | PNT-0316 e PNT-0317 Accettate: granularità e profilo aritmetico parametrico |
| Nucleo di controllo | PNT-0318…0328 Accettate: profilo `talec-funzioni*` |
| Moduli | PNT-0329…0349 Accettate: collegamento separato, TALI, TALO, TALP |
| RIM1 | PNT-0350…0358 Accettate: rappresentazione intermedia minima e diagnostica |
| Comando unificato | PNT-0359…0479 in Bozza: T0Z1, RIG1 e un solo comando da uno a quattro file |

La storia normativa dettagliata è nell’
[`INDICE delle PNT`](docs/normativa/INDICE.md); la storia puntuale del codice
rimane nel controllo di versione.
