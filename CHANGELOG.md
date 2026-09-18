# Changelog

Tutte le modifiche rilevanti a TALE sono documentate in questo file.

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.1.0/).
Il progetto adotterà il [Versionamento Semantico](https://semver.org/lang/it/)
quando pubblicherà artefatti versionati della catena degli strumenti.

## [Unreleased]

### Modificato

- Riorganizzata la documentazione attorno a responsabilità esplicite: visione
  e stato in `docs/progetto/`, descrizione informativa del linguaggio in
  `docs/linguaggio/`, canone e processo in `docs/normativa/`. I percorsi storici
  restano disponibili, ma sono dichiarati ausiliari.
- Riscritti gli ingressi principali con italiano corrente e una distinzione
  sistematica fra visione, norma, attuazione ed evidenza.
- Consolidato `talec.seed`: i rami specifici F3 sono sostituiti da un solo
  analizzatore LL(1) per F2/F3a…F3km. Il comportamento normativo resta quello
  delle PNT-0016…0315 Accettate: zero–tre binding, uno–74 operandi,
  `più`/`meno`/`per` e diagnostiche 1001…1007.
- Consolidati i 299 oracoli F3 in `verifica-profili-f3-tale.py`. Gli obiettivi
  storici `make verifica-f3X-tale` restano disponibili tramite una regola
  parametrica; l’aggregato controlla 299 canoni e 841 negativi.
- Ridotto il `Makefile` eliminando elenchi e ricette F3 duplicati; aggiornati
  l’aiuto e l’aggregato `verifica-onda-f-host`.
- Rigenerati gli artefatti strutturati dopo il consolidamento:
  `talec.seedbc` 8.123 byte, `talec-talo.seedbc` 9.028 byte e
  `abbassa-talec.seedbc` 32.538 byte. Tutti rientrano nel limite di 65.536
  byte, quindi `verifica-seed-lower-talec` esegue ora il confronto VM completo.
- Riallineati README, guide Onda F, mappa agentic, indice normativo e testi Seed
  allo stato F3km effettivamente attuato.

### Aggiunto

- Aggiunte la panoramica tematica delle PNT e due proposte in stato **Bozza**:
  PNT-0316, sul criterio di granularità e consolidamento normativo, e PNT-0317,
  che offre una specifica unitaria del profilo aritmetico F2–F3km senza
  modificare il canone vigente.
- Corpus negativo Fase 1 per TALO e Mach-O, incluso il controllo dei casi
  `senza-lc-main` e `sizeofcmds-oltre`.
- Verifica prodotto Onda F completa: `talec` → `taleas` → `taleld` → Mach-O
  pre-firma, firma ad hoc ed esecuzione con uscita 42.

### Stato normativo e delle onde

- PNT-0000…0010, PNT-0012…0013 e PNT-0015…0315: Accettate secondo
  `docs/normativa/INDICE.md`; PNT-0001 è Fondativa.
- PNT-0011 e PNT-0014 restano Bozze e non sono trattate come canone.
- PNT-0316 (granularità del processo) e PNT-0317 (profilo aritmetico
  consolidato) sono nuove Bozze: documentano la razionalizzazione proposta ma
  non sostituiscono ancora PNT-0315 né la serie vigente.
- Onda C3 chiusa: macchina Seed e prova minima del prodotto.
- Onda D chiusa: grammatica, forma dei moduli, specifica e oracolo di abbassamento.
- Onda E chiusa: `abbassa` prodotto sulla Seed VM; percorso esadecimale E2
  deprecato come primario.
- Onda F attuata fino a F3km. Un incremento successivo richiede una nuova PNT;
  non viene anticipato nel codice o nella roadmap.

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

La storia normativa dettagliata è nell’
[`INDICE delle PNT`](docs/normativa/INDICE.md); la storia puntuale del codice
rimane nel controllo di versione.
