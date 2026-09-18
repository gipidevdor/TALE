# Vettori RIM1

Questi vettori riguardano le PNT-0350…0358 **Accettate** e costituiscono il
riferimento canonico del confine RIM1 nel profilo definito da tali proposte.

`controllo.rim1.hex` conserva il nome storico ed è la serializzazione
deterministica del dimostratore nel quale `principale` definisce
`limite: Intero = 1 più 1` e presta lo stesso vettore di quattro byte a
`misura` prima con la lunghezza diretta `1 più 0`, poi con `limite`. La prova
statica `1…4` del legame non diventa autorità serializzata: il validatore RIM1
la ricostruisce dall'inizializzatore osservabile. Puntatore e lunghezza
attraversano separatamente la chiamata e l'accesso è totalizzato. Il prodotto
di fondazione e l'oracolo devono produrre gli stessi 421 byte; la parte
posteriore consuma il formato direttamente, senza ricostruire TALE-0.

Lo stesso riferimento costituisce il confine riproducibile fra
`talec-ri-minima.seedbc` (50.559 byte) e
`talec-ri-minima-backend-e2e.seedbc` (30.495 byte). La prova sulla macchina di
fondazione usa l'uscita del primo stadio come file esterno dell'involucro
seedbc del secondo e verifica che il Mach-O coincida con il prodotto
monolitico storico. Ingressi vuoto, troncato, con magia corrotta o byte residuo
sono materializzati senza interpretazione ospitante e producono dal prodotto
diagnostiche `TRD1` di 35 byte, con codice stabile e posizione 0, 0, 420 e 421.

PNT-0412 **Bozza** aggiunge il candidato d'ingresso sorgente esterno per tutti
i dieci profili RIM1 Accettati. PNT-0413 **Bozza** appende cinque profili in
prodotti distinti, senza modificare validatore e artefatti del canone.
PNT-0414 **Bozza** fonde questi ingressi: `talec` non riceve più un profilo e la
parte anteriore Seed sceglie la forma minima sufficiente. PNT-0415…0427
**Bozze** antepongono allo stesso ingresso le parti RIG1 componibile e scalare:
diciotto grafi funzionali, inclusi quelli con due legami dipendenti, iterazione
finita e vettori compatti da uno a tre elementi conservati nella visita
dinamica o passati a una procedura, più accesso e lunghezza del vettore
posseduto nel frame, tre prestiti singoli e due doppi prestiti immutabili
call-scoped, oltre a due composizioni e alla coppia modulare PNT-0330,
raggiungono la RI
generale, mentre le
quindici classi qui elencate continuano a usare RIM1 senza alcuna opzione
pubblica. La tabella seguente
documenta i discriminanti RIM1 attesi come evidenza interna, non opzioni del
comando:

| Profilo | Numero | Vettore sorgente |
| --- | ---: | --- |
| `funzioni` | 0 | [`../funzioni/somma-42.tale`](../funzioni/somma-42.tale) |
| `variabili` | 1 | [`../variabili/un-locale.tale`](../variabili/un-locale.tale) |
| `selezione` | 2 | [`../selezione/vero.tale`](../selezione/vero.tale) |
| `controllo` | 3 | [`../controllo/ambiti-fratelli.tale`](../controllo/ambiti-fratelli.tale) |
| `iterazione` | 4 | [`../iterazione/somma-intervallo.tale`](../iterazione/somma-intervallo.tale) |
| `dati` | 5 | [`../dati/visita-coppia.tale`](../dati/visita-coppia.tale) |
| `sequenza` | 6 | [`sequenza.tale`](sequenza.tale) |
| `sequenza-parametrica` | 7 | [`sequenza-parametrica.tale`](sequenza-parametrica.tale) |
| `inoltro-sequenza` | 8 | [`inoltro-sequenza.tale`](inoltro-sequenza.tale) |
| `vista-byte` | 9 | [`controllo.tale`](controllo.tale) |
| `aggregati` | 10 | [`../aggregati/visita-vettore.tale`](../aggregati/visita-vettore.tale) |
| `passaggio-aggregati` | 11 | [`../passaggio-aggregati/accesso-parametro.tale`](../passaggio-aggregati/accesso-parametro.tale) |
| `memoria` | 12 | [`../memoria-posseduta/accesso-quarto.tale`](../memoria-posseduta/accesso-quarto.tale) |
| `prestito` | 13 | [`../prestiti/accesso-prestato.tale`](../prestiti/accesso-prestato.tale) |
| `doppio-prestito` | 14 | [`../doppio-prestito/somma-estremi.tale`](../doppio-prestito/somma-estremi.tale) |

Il vettore `vista-byte` conserva inoltre le prove differenziali iniziali:

- `controllo.tale` è il sorgente dei 421 byte canonici;
- `controllo-variante.tale` cambia un solo valore osservabile e produce un
  Mach-O distinto con uscita 43 invece di 42;
- `errore-sintassi.tale` produce `TFD1` alla riga 1, colonna 1;
- `talec-ri-minima-frontend.seedbc` misura 55.523 byte e contiene la parte anteriore
  Seed parametrica, non il significato del sorgente nell'involucro ospitante.
- `talec-ri-estesa-frontend.seedbc` e
  `talec-ri-estesa-backend-e2e.seedbc` misurano 56.801 e 31.877 byte e coprono
  `0…14`; i prodotti `talec-ri-minima*` restano byte-identici.
- `talec-parte-anteriore.seedbc` misura 56.478 byte, non riceve un numero di profilo e
  riproduce automaticamente le stesse quindici RIM1 attese.
- `talec-parte-anteriore-scalare.seedbc` misura 49.191 byte, accetta al massimo
  485 byte e restituisce T0Z1 o TFD1; il trasformatore RIG1 separato misura
  17.306 byte e l'ingresso scalare al limite produce un involucro da 49.805
  byte. Il caso
  `passaggio-aggregati/accesso-parametro.tale` produce T0Z1/RIG1/TALO da
  127/135/411 byte; i casi `memoria-posseduta` producono T0Z1/RIG1 da
  83/81 e 77/85 byte; i tre casi `prestiti` producono T0Z1/RIG1/TALO da
  127/135/419, 121/134/387 e 148/146/434 byte; i due casi `doppio-prestito`
  producono 215/185/529 e 213/183/527 byte. Tutti terminano con 42.
- `talec-parte-anteriore-componibile.seedbc` misura 65.134 byte e restituisce
  T0Z1 per tre grammatiche composte, inclusi i risultati locali con produttori
  nominali; per questa classe raccoglie prima tre testate e intervalli in una
  tabella interna da 24 byte e legge poi i corpi delimitati. Per PNT-0411 i
  corpi osservatori riusano l'analizzatore sintattico aritmetico e il costruttore T0Z1 comuni;
  PNT-0450/0451 vi aggiungono fino a due legami locali `Intero`: il secondo
  dipende dal primo e ciascuno è valutato una volta e riusato; PNT-0452 porta
  nello stesso ambiente zero o un parametro `Intero`, inoltrato come letterale
  dalla chiamata e caricato una volta nel DAG; PNT-0453 consente una misura
  aritmetica chiusa e la piega nel medesimo letterale T0Z1 canonico; PNT-0454
  conserva invece una somma nel locale del chiamante e riusa lo stesso valore
  SSA nelle due chiamate osservatore; PNT-0455 fa dipendere la somma da una base
  locale precedente e riusa l'unica definizione della base nei due operandi,
  senza ampliare il limite di risorse; PNT-0456 sposta base e misura in una
  coordinatrice unaria chiamata dall'ingresso nullario, PNT-0457 risolve per
  ambito coordinatrice, parametro e tre legami strutturali, PNT-0458 rende
  parametrica a zero o una misura la sequenza scalare, PNT-0459 alimenta la
  coordinatrice con un accesso totalizzato a vettore compatto, PNT-0460
  applica prima il secondo osservatore a tale valore e PNT-0461 seleziona
  nominalmente anche il primo; PNT-0462 raccoglie invece una procedura
  produttrice unaria distinta, la conserva all'indice `5` e sposta la
  coordinatrice all'indice `6`; PNT-0463 permette a quella fase di costruire
  un `Prodotto[Intero,Intero]` e inoltrarlo per valore, mentre PNT-0464 ne fa
  proiettare entrambe le componenti e le instrada separatamente nei due
  osservatori; PNT-0465 conserva poi il `RisultatoIntero` selezionato fino al
  chiamante, PNT-0466 lo inoltra al consumatore storico prima della
  totalizzazione esplicita, PNT-0467 produce mediante una chiamata scalare il
  carico del secondo esito, PNT-0468 produce con una seconda chiamata il
  ripiego finale, PNT-0469 produce il secondo esito con il verificatore
  binario nominato `controllaSintassi`, PNT-0470 ricava il ripiego mediante
  `recupera` da un secondo esito prodotto da `controllaTipi` e PNT-0471
  conserva quest'ultimo nel legame locale `r: RisultatoIntero` prima del
  recupero, senza ripeterne la valutazione; PNT-0472 inoltra lo stesso `r`
  anche come argomento strutturato di `combina` prima del recupero; PNT-0473
  lo fa attraversare la procedura identità tipata `inoltraDiagnostica` prima
  del secondo confine, conservando una sola produzione SSA; PNT-0474 aggiunge
  il locale distinto `s`, prodotto da `controllaSintassi`, inoltra `s` e
  conserva `r` come scrutinio esclusivo del recupero; PNT-0475 consegna invece
  alla politica finale l'esito della coordinatrice, `s` inoltrato e `r` ancora
  strutturato, che vengono scrutinati in sette blocchi RIG1;
  il trasformatore RIG1 separato misura 17.306 byte e porta il nuovo vettore
  a 1.297 byte, con TALO fino a 2.023 byte,
  conservando la
  tabella completa a nove simboli.
PNT-0476 **Bozza** affianca a questa parte anteriore un candidato Seed da
20.138 byte per la grammatica PNT-0407: il comando pubblico produce T0Z1/RIG1/
TALO da 242/394/730 byte e un eseguibile con uscita 42. Il candidato comune da
65.121 byte e il trasformatore canonico da 17.306 byte restano byte-identici;
l'ospite non analizza il sorgente.
PNT-0477 **Bozza** aggiunge un candidato Seed da 20.404 byte per PNT-0408: il
comando pubblico produce T0Z1/RIG1/TALO da 261/402/746 byte, conserva i due
risultati in `X0`…`X3` e il ripiego scalare in `X4`, quindi esegue con uscita
42. L'involucro comune misura 57.221 byte e i prodotti da 65.121/17.306 byte
restano invariati.
PNT-0478 **Bozza** aggiunge il candidato PNT-0409 da 21.297 byte: il comando
pubblico produce T0Z1/RIG1/TALO da 394/643/1.003 byte e conserva due
verificatori unari, parametri, unioni e ripiego in `X4`. L'involucro comune
misura 60.000 byte, lascia 5.536 byte sotto `FILE_CAP` e l'esecuzione termina
con 42.
PNT-0479 **Bozza** aggiunge il candidato PNT-0410 da 21.813 byte: il comando
pubblico produce T0Z1/RIG1/TALO da 436/659/1.035 byte e conserva coppie
atteso/osservato, confronto, contenuto d'errore e due risultati distinti.
L'involucro comune corrente misura 62.735 byte, lascia 2.801 byte sotto
`FILE_CAP` e l'esecuzione termina con 42.

Su macOS arm64 lo stesso comando compila, per esempio, tre classi sorgente
diverse con:

```text
make compila SORGENTE=docs/normativa/vettori/ri-minima/controllo.tale USCITA=build/controllo
make compila SORGENTE=docs/normativa/vettori/funzioni/somma-42.tale USCITA=build/somma
make compila SORGENTE=docs/normativa/vettori/doppio-prestito/somma-estremi.tale USCITA=build/prestiti
```

Verifica: `make verifica-ri-minima-tale` e, su macOS arm64,
`make prova-talec-ri-minima-vm`.
