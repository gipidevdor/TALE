# Guida al linguaggio TALE

Questa sezione rende leggibili i profili già normati e attuati. Non definisce
nuove forme linguistiche e non sostituisce la PNT-0001 o le PNT Standard
Accettate.

TALE completo è più ampio del sottoinsieme oggi accettato da `talec`. Per
evitare equivoci, la documentazione distingue sempre:

- il **linguaggio progettato**, descritto dal documento fondativo e dalle PNT
  tematiche;
- il **profilo attuato**, che costituisce il contratto realmente esercitato
  dalla catena corrente;
- gli **esperimenti o le bozze**, che non sono ancora canone.

## Profili attuati

Il prodotto ufficiale di `talec` espone **due** profili canone, distinti e
entrambi Accettati:

1. **Aritmetico F2–F3km** — pochi binding interi, operatori `più`/`meno`/`per`,
   fino a settantaquattro operandi. Guida:
   [`profilo-aritmetico.md`](profilo-aritmetico.md). Modulo Seed: `talec.seed`.
2. **Nucleo di controllo** — procedure, locali immutabili, selezione pura,
   ambiti/controllo, iterazione limitata (`T0F1`…`T0I1`). Guida:
   [`profilo-nucleo-controllo.md`](profilo-nucleo-controllo.md). Moduli Seed:
   `talec-funzioni*` (profilo canone nominato; non fuso in `talec.seed` per
   limiti di abbassamento).

Le sigle storiche F2, F3a, …, F3km designano tappe cumulative di accettazione
e prova del solo profilo aritmetico; non sono modalità che l’utente debba
selezionare nel sorgente.

## Lessico e stile

I termini del linguaggio non sono liberamente intercambiabili. Nel profilo
attuato, per esempio, `sia` introduce un'associazione di nome immutabile e `restituisce`
stabilisce il valore del processo. Sinonimi come `ritorna` non sono ammessi.

L’uso dell’italiano non elimina la precisione formale: identificatori,
letterali, punteggiatura, intervalli numerici e diagnostiche sono sottoposti a
regole esatte. Quando questa guida usa una parafrasi, la forma in codice resta
quella stabilita dalla norma.

Per la prosa tecnica si usa il
[repertorio terminologico](../terminologia/REPERTORIO.md), che distingue termini
normati, preferiti, storici e interni senza riscrivere nomi pubblici o documenti
normativi già accettati.

## Percorsi normativi

- [PNT-0001 — Documento fondativo](../normativa/proposte/PNT-0001-documento-fondativo.md)
- [PNT-0013 — Perimetro del primo `talec`](../normativa/proposte/PNT-0013-talec-fase6.md)
- [PNT-0016 — Profilo minimo F2](../normativa/proposte/PNT-0016-sottoinsieme-talec-f2.md)
- [Indice completo della famiglia F3](../normativa/INDICE.md)
