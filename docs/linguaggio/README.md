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

## Canone attuato e comando candidato

Le norme Accettate conservano **due linee di prodotto** distinte. Sono
contratti di compatibilità e prova, non scelte che il sorgente o il comando
pubblico debbano esporre:

1. **Aritmetico F2–F3km** — pochi binding interi, operatori `più`/`meno`/`per`,
   fino a settantaquattro operandi. Guida:
   [`profilo-aritmetico.md`](profilo-aritmetico.md). Modulo Seed: `talec.seed`.
2. **Profilo canone nominato** — procedure, locali immutabili, controllo,
   iterazione, dati compatti, possesso e prestiti (`T0F1`…`T0B1`), con moduli,
   interfacce e confine RIM1 in percorsi dedicati fino a PNT-0358. Guida:
   [`profilo-nucleo-controllo.md`](profilo-nucleo-controllo.md). Moduli Seed:
   `talec-funzioni*` (profilo canone nominato; non fuso in `talec.seed` per
   limiti di abbassamento).

Le PNT-0412 e PNT-0413 **Bozze** mantengono ingressi espliciti soltanto come
riferimenti di sviluppo. PNT-0414 li fonde nel comando candidato
`talec sorgente.tale -o programma`: non esiste `--profilo`, e una parte
anteriore Seed sceglie la forma minima sufficiente. PNT-0415…0426 fanno
convergere sulla RIG1 la prima composizione, diciotto grafi funzionali scalari,
due legami dipendenti nel quarto, iterazione finita nel quinto, accesso
totalizzato alla coppia nel sesto, un vettore binario nominato nel settimo,
tre descrittori compatti da uno a tre elementi, lo stesso vettore conservato
nella visita dinamica nell'ottavo e il controllo con unione tipata;
l'undicesimo grafo passa il descrittore per valore a una
procedura, due conservano il vettore da quattro membri in una cella posseduta
del frame, tre lo prestano singolarmente e gli ultimi due correlano proprietari
distinti senza copiarli né farne fuggire gli indirizzi. PNT-0427 **Bozza**
estende lo stesso comando alla forma
`talec libreria.tale principale.tale -o programma`: le unità sono convalidate
separatamente e il legame qualificato produce una RIG1 ordinaria, senza
selettori di profilo. Le quindici classi storiche restano un ripiego RIM1
interno; interfacce multi-simbolo e grafi modulari non sono ancora fusi.
Nessuna di queste Bozze modifica il canone Accettato
`0…9` o introduce un nuovo profilo.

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
