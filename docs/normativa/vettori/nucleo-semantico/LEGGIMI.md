# Nucleo semantico, TALE-0 e RI generale

Vettori candidati delle PNT-0361…0375, tutte in stato **Bozza**.

`fibonacci-10.tale` usa esclusivamente dichiarazioni `funzione`, valori interi,
applicazioni, uguaglianza, alternativa non stretta, somma e sottrazione
controllata. La funzione principale attraversa inoltre una chiamata a due
argomenti, così da verificare che la parte posteriore non dipenda dalla sola
firma ricorsiva unaria. La verifica produce in `build/`:

- `nucleo-fibonacci-55.tale0.json`: significato sorgente tipato e risolto;
- `nucleo-fibonacci-55.rig1.json`: calcolo eseguibile a blocchi;
- `nucleo-fibonacci-55.codice.bin`: istruzioni AArch64;
- `nucleo-fibonacci-55.talo`: oggetto validato;
- `nucleo-fibonacci-55.macho.pre`: eseguibile prima della firma.

`fattoriale-5.tale` aggiunge una riduzione ricorsiva moltiplicativa. Produce gli
artefatti omonimi `nucleo-fattoriale-120.*`, una RIG1 da 253 byte, un TALO da
495 byte e `MUL X0, X1, X0`; l'eseguibile firmato termina con 120.

[`selezione-con-unione.tale`](selezione-con-unione.tale) attraversa entrambi i
rami di una selezione, trasferisce il risultato a un parametro `Intero` del
blocco `unione` e produce 42. La RIG1 misura 245 byte e il TALO 478 byte.

[`prodotto-binario-ri.json`](prodotto-binario-ri.json) è il primo vettore
direttamente espresso nella RI generale: costruisce `(20, 22)`, proietta le due
componenti e produce 42. La RIG1 misura 95 byte e il TALO 316 byte. Non propone
da solo una grafia TALE o una forma TALE-0 per il prodotto.

[`prodotto-binario.tale`](prodotto-binario.tale) riusa invece la coppia
letterale e l'accesso totalizzato di PNT-0323 nel sottoinsieme statico di
PNT-0371. Il confine conserva prodotto, indice e ripiego nella TALE-0 centrale,
quindi specializza l'accesso nella RIG1 da 80 byte e nel TALO da 292 byte; il
Mach-O prodotto termina con 42. Indice dinamico, indice statico fuori dominio e
ripiego non letterale restano fuori da questo profilo ristretto.
PNT-0372 usa inoltre [`../dati/secondo.tale`](../dati/secondo.tale) per provare
lo stesso prodotto interamente nella catena Seed: `T0D1` da 119 byte, `T0Z1`
da 76 byte, RIG1 da 80 byte, TALO da 292 byte e Mach-O con uscita 42.
PNT-0373 usa [`../aggregati/accesso-diretto.tale`](../aggregati/accesso-diretto.tale):
il vettore binario nominato attraversa T0A1 da 159 byte, viene normalizzato
nello stesso prodotto T0Z1/RIG1 e termina con 42. Arità uno e tre, indice
calcolato, più legami e uso ripetuto restano fuori dal profilo monouso.
PNT-0374 usa [`../aggregati/riuso-binario.tale`](../aggregati/riuso-binario.tale):
due accessi complementari conservano un legame composto T0Z1 da 130 byte e
producono una RIG1 da 95 byte con una sola costruzione, due proiezioni, TALO da
316 byte e Mach-O con uscita 42. PNT-0375 produce la stessa T0Z1 direttamente
dal sorgente, senza documento T0A1; il percorso migrato resta un oracolo
byte-identico. Indici ripetuti e più di due usi restano fuori.

[`somma-binaria-ri.json`](somma-binaria-ri.json) inietta ed esegue entrambe le
varianti di `Somma[Intero,Intero]`. Il terminale nomina due blocchi distinti,
ciascuno con un parametro per il contenuto; i risultati 20 e 22 producono 42.
La RIG1 misura 305 byte e il TALO 572 byte. Sintassi TALE, TALE-0 e ABI delle
varianti restano fuori dal profilo.

Il verificatore costruisce inoltre sette RI generali, quattro sorgenti
composte, tre unioni, tre prodotti RI, cinque prodotti nominati e tre somme
ostili; deve rifiutare: formato
sconosciuto, operazione sconosciuta, uso non definito, arco verso un blocco
assente ed effetto non vuoto nel profilo puro.

```text
make verifica-nucleo-semantico-tale
make prova-nucleo-semantico-run  # Apple Silicon
```

L'oracolo non è `talec`. Le verifiche Seed dedicate confrontano separatamente
T0Z1, RIG1, TALO e Mach-O con questi riferimenti.
