# Il progetto TALE

TALE nasce da un’idea semplice ma esigente: un linguaggio in italiano non deve
limitarsi a sostituire alcune parole chiave di un linguaggio inglese. Deve
possedere un lessico tecnico coerente, una grammatica esplicita, una semantica
verificabile e una catena di strumenti che renda riconoscibile l’origine di
ogni artefatto.

Questa pagina offre una lettura d’insieme. Non sostituisce il documento
fondativo: identità, principi e decisioni generali rimangono normati dalla
[PNT-0001](../normativa/proposte/PNT-0001-documento-fondativo.md).

## Un linguaggio, non una localizzazione

L’italiano tecnico normato svolge tre funzioni. Prima di tutto rende esplicito
il rapporto tra frase sorgente e significato. In secondo luogo riduce la
proliferazione di sinonimi: un concetto possiede un termine ufficiale, usato
con lo stesso valore nella grammatica, nelle diagnostiche e nella
documentazione. Infine obbliga il progetto a spiegare i propri passaggi senza
nascondersi dietro consuetudini importate da altre catene di strumenti.

Il lessico chiuso non significa prosa ornamentale. Significa che una forma
ammessa deve poter essere analizzata in modo deterministico e ricondotta a una
sola rappresentazione TALE-0. La lingua naturale fornisce la superficie; la
norma tecnica ne delimita l’interpretazione.

## Autonomia come verificabilità

TALE persegue una catena autonoma non per rifiutare ogni strumento esterno, ma
per conservare il controllo sul prodotto. Gli script eseguiti nell’ambiente ospite sono ammessi come
oracoli, generatori di confronto e strumenti diagnostici. Non possono però
diventare, senza una decisione normativa esplicita, il compilatore,
l’assemblatore o il collegatore ufficiale.

La catena prevista è:

```text
sorgente TALE
  → forma univoca TALE-0
  → rappresentazione intermedia
  → istruzioni AArch64
  → oggetto TALO
  → eseguibile Mach-O
```

Nell’avvio iniziale alcuni passaggi sono accorciati deliberatamente. Il primo
profilo di `talec`, per esempio, può abbassare TALE-0 direttamente verso
AArch64 o TALO. Questa scorciatoia è normata e circoscritta: non elimina la RI
dall’architettura completa.

## Correttezza prima dell’ampiezza

Il progetto procede mediante profili piccoli, verificabili e cumulativi. Tale
metodo ha permesso di dimostrare realmente la produzione di un Mach-O che
termina con codice `42`, invece di limitarsi a descrivere una futura catena di strumenti.
Ha anche prodotto una frammentazione eccessiva delle PNT del profilo F: una
variazione del numero di operandi è stata spesso registrata come nuova
proposta. PNT-0316 e PNT-0317, Accettate, affrontano questa deriva: la prima
fissa il criterio di granularità, la seconda consolida il profilo aritmetico
senza riscrivere retroattivamente il canone storico.

L’obiettivo della nuova organizzazione è conservare la precisione delle prove
e recuperare la leggibilità concettuale. Una capacità parametrica deve essere
spiegata come capacità parametrica; i singoli casi appartengono ai vettori di
conformità, non necessariamente a centinaia di narrazioni quasi identiche.

La pianificazione segue la
[strategia di autocompilazione](STRATEGIA-DI-AUTOCOMPILAZIONE.md) e la
[scala di autosufficienza](SCALA-AUTOSUFFICIENZA.md): ogni fase deve aprire una
nuova classe di programmi, maturare una proprietà del compilatore e ridurre la
distanza da `talec` scritto in TALE. La stessa pagina distingue gli stadi che
sono già osservabili da quelli ancora incorporati o mancanti.

## Quattro piani da non confondere

| Piano | Domanda | Fonte principale |
| --- | --- | --- |
| Visione | Che cosa vuole diventare TALE? | PNT-0001 e questa guida informativa |
| Norma | Quali contratti sono stati adottati? | PNT Accettate e indice ufficiale |
| Attuazione | Che cosa realizza oggi il codice? | `src/`, specifiche tecniche e stato del progetto |
| Evidenza | Che cosa è stato effettivamente verificato? | vettori, prove e comandi riproducibili |

Una descrizione responsabile deve indicare sempre a quale piano appartiene.
Dire che la catena completa prevede una RI non implica che la RI completa sia
già implementata. Dire che un oracolo Python accetta un vettore non equivale a
dire che il prodotto ufficiale è scritto in Python. Dire che una PNT è Bozza
non equivale ad adottarne le decisioni.

## Proseguire la lettura

- [Architettura del deposito e della catena](ARCHITETTURA.md)
- [Stato effettivo e limiti](STATO.md)
- [Scala di autosufficienza e stadi del compilatore](SCALA-AUTOSUFFICIENZA.md)
- [Strategia di autocompilazione](STRATEGIA-DI-AUTOCOMPILAZIONE.md)
- [Piano delle capacità](PIANO-DELLE-CAPACITA.md)
- [Matrice di conformità](MATRICE-DI-CONFORMITA.md)
- [Base fidata](BASE-FIDATA.md)
- [Repertorio terminologico](../terminologia/README.md)
- [Guida al linguaggio](../linguaggio/README.md)
- [Panoramica normativa](../normativa/PANORAMICA.md)
