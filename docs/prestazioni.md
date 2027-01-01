<!-- SPDX-License-Identifier: Apache-2.0 -->

# Quanto passa fra una modifica e il programma?

Per chi scrive una funzione la misura decisiva è il tempo tra il salvataggio
e il momento in cui può eseguire il programma aggiornato. In TALE quel tempo
comprende le dimostrazioni necessarie, il controllo dei byte e la firma locale.
Una diagnosi veloce è utile anche quando la dimostrazione completa richiede più tempo.

## Quanto costa prendere in prestito otto byte?

In [prestito](../esempi/prestito.tale) i due intervalli sono disgiunti.
La prima vista autorizza la lettura del tono e la seconda riceve il negativo.
Il compilatore verifica [accessi, durate e rilascio](memoria.md) prima di
emettere il calcolo scalare. Il sorgente diretto di confronto ha lo stesso
contratto e restituisce `se tono == 0 { 255 } altrimenti { 255 - tono }`.

Sul Mac Apple Silicon le [prove native](../prove/test_memoria_locale_nativa.py)
confrontano i byte riscontrati delle immagini firmate sullo stesso percorso.
Le due versioni hanno 744 byte di testo ARM64 su 33 104 byte di immagine.
Il corpo usa 16 istruzioni, due salti condizionati, una selezione, nessuna
chiamata e quattro accessi alla pila. Il picco temporaneo di 16 byte è comune.
Il controllo usa `x0`, `x1`, `x19`, SP e NZCV. Proprietari e viste non richiedono
registri aggiuntivi. La CPU combina un confronto e una sottrazione su un solo
tono. L’esempio elabora un solo byte per ingresso e non propone un calcolo vettoriale autonomo.
La [prova nativa](../prove/test_memoria_locale_nativa.py) confronta anche
i risultati su tutti i 256 valori con quelli dell’interprete.

Per ciascuna variante apri `./talec prestito.tale --continuo` su una copia
privata. Cambia il massimo nella precondizione da 232 a 254, di uno alla volta.
Cronometra da prima della scrittura alla risposta dopo Invio. Verifica
fuori tempo la firma e il risultato all’estremo appena ammesso. Scarta
le prime tre modifiche e prendi il diciannovesimo dei venti tempi ordinati.

| Variante | Mediana | p95 |
| --- | ---: | ---: |
| Calcolo diretto | 33,6 ms | 66,7 ms |
| Blocco con trasferimento, prestiti e due uscite | 31,3 ms | 50,0 ms |

Durante la misura erano attive altre prove sulla stessa macchina. Le domande sui permessi
rimangono identiche cambiando il limite, quelle sul dominio e sui valori dei
byte vengono ricostruite. Il p95 osservato resta sotto 100 ms per entrambe.
L’uguaglianza del codice eseguibile permette di attribuire la differenza dei
tempi di compilazione alla preparazione, alle prove e alla variabilità del Mac.
Per confrontare il costo di un accesso nativo l’esempio diretto e quello con
viste compiono le stesse operazioni.

## Qual è il costo di restituire una vista?

In [viste](../esempi/viste.tale) il compilatore specializza tre funzioni
private sullo stesso blocco. La [prova nativa](../prove/test_viste_native.py)
confronta il testo ARM64 delle due immagini firmate sul medesimo percorso.
Con il solo calcolo `255 - tono` e con i prestiti si ottengono gli stessi byte.
Il corpo ha sei istruzioni, un salto condizionato, due accessi alla pila e
zero chiamate. Il picco è 16 byte. Il piano riporta letture di NZCV, SP,
`x0`, `x1`, `x19` e scritture di NZCV, SP, `x0`, `x1`. Il programma calcola
un solo valore intero per ingresso. La CPU esegue il calcolo scalare e il
compilatore risolve origini e durate prima di generare le istruzioni.

Con `--continuo` ho ripetuto le modifiche della soglia da 232 a 254 con
il metodo descritto sopra. Per ogni modifica ho verificato la firma e
il valore al limite superiore fuori dal tempo misurato. Ogni serie comprende
venti misure dopo tre modifiche di avvio.

| Ordine delle serie | p95 diretto | p95 con viste |
| --- | ---: | ---: |
| Prima il calcolo diretto | 58,0 ms | 32,1 ms |
| Prima il calcolo con viste | 30,4 ms | 31,9 ms |

La prima serie diretta mostra la variabilità del Mac. Le modifiche cambiano
il dominio di ingresso e conservano le formule sulle durate. I tempi
descrivono il riuso delle prove in questo caso specifico.

## Quanto costa scegliere il byte durante l’esecuzione?

In [finestra](../esempi/finestra.tale) i due valori ammessi di `posizione`
producono una selezione ARM64. Il compilatore usa la CPU scalare. La scelta
fra due interi richiede una sola selezione e i byte locali diventano valori
scalari prima dell’emissione. La [prova nativa](../prove/test_finestra_nativa.py)
confronta il testo eseguibile con quello di
`se posizione < 2 { tono } altrimenti { 255 - tono }` a parità di firma sorgente
e contratto. I byte coincidono. Il corpo di 16 istruzioni contiene due salti
condizionati, una selezione, zero chiamate e quattro accessi alla pila.
Usa al massimo 16 byte di pila. Legge NZCV, SP, `x0`, `x1`, `x19`, `x21`
e scrive NZCV, SP, `x0`, `x1`. I 512 ingressi del contratto sono verificati
anche con `--compila --lotto -` e `--interpreta --lotto -`.

In una prima misura con altre suite attive ho usato `--continuo`, cambiando
il limite di `tono` da 232 a 254. Ho escluso tre avvii e verificato fuori tempo
firma ed esito per entrambe le posizioni dopo ogni modifica. Sui venti tempi
utili il calcolo diretto ha richiesto 84,5 ms di mediana e 162,5 ms al p95.
Con le viste ho misurato 96,4 ms e 174,6 ms. In queste condizioni entrambi
superano il traguardo dei 100 ms al p95. Per isolare il costo della prova
degli indici occorre ripetere la misura a macchina libera.

## Quando si scende sotto 100 ms dalla modifica alla firma?

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0, apri un processo
con `./talec fonte.tale --continuo`. Il primo avvio prepara e firma anche
i nuclei di lettura. La prima risposta arriva dopo 390 ms per la guardia e
429 ms per la tavola. Dopo ogni salvataggio un Invio chiede una nuova firma.
Il processo conserva i canali dei nuclei e le [risposte alle formule identiche](verifica.md#quando-due-controlli-possono-condividere-una-risposta).
La sessione finisce quando chiudi l’ingresso ordinario.

Prima della modifica, riaprendo il processo per ogni commento, il p95 era
318,1 ms sulla guardia e 349,8 ms sulla tavola. Con i soli canali aperti,
per la tavola una lettura richiedeva circa 6 ms, le prove del sorgente
42–53 ms, la produzione con riscontro 28–29 ms e la pubblicazione circa
18 ms. Il profilo continuo riutilizza le risposte sugli obblighi rimasti
uguali. La CPU confronta le formule esatte e distribuisce le nuove domande
su un massimo di quattro processi Z3. Ogni eseguibile passa dal riscontro
dei salti, dalla verifica della memoria e dalla firma locale.

| Modifica | Guardia, mediana / p95 | Cornice da 4112 byte, mediana / p95 |
| --- | ---: | ---: |
| Commento | 30,8 / 31,5 ms | 44,6 / 46,1 ms |
| Calcolo equivalente | 37,1 / 38,1 ms | 60,9 / 61,6 ms |
| Risultato diverso | 37,6 / 37,9 ms | 60,8 / 63,3 ms |

Per ripetere la misura usa [INTERI](../prove/test_induzione_guardie.py) con
argomento 10 e [larga(128)](../prove/test_ricorsione_composta.py) con
profondità 1 e campi da 0 a 127. Per ciascun programma esegui le tre serie
in tabella nello stesso processo. In ogni serie varia i da 0 a 22 aggiungendo
un commento con il numero di revisione. Nella seconda serie aggiungi
`+ i - i` al calcolo di `conta(n - 2) + 2` o al valore di `c127`.
Nella terza, per la guardia, aggiungi i al contratto sul risultato di
`conta` e al valore ricevuto da `prepara(n)`, confronta il figlio con i
e sottrai i da `conta(k - 1)` nel corpo della privata. Il risultato atteso
è 10 + i. Per la tavola scrivi direttamente 127 + i nell’ultimo campo.
Sostituisci sempre i con la cifra o le cifre corrispondenti.

Cronometra da prima della scrittura fino alla lettura della conferma di
pubblicazione. Fuori dal tempo controlla ogni eseguibile con
`codesign --verify --strict` e confronta tutte le parole prodotte.
Scarta i primi tre tempi di ciascuna serie e prendi il diciannovesimo
dei venti ordinati per il p95. Una seconda serie con altre prove sul Mac
ha dato un p95 di 54,4 e 80,1 ms per la modifica del risultato.

### Che cosa cambia con le cornici più grandi?

Il [gruppo di 16 funzioni](../prove/test_salti_estesi.py) supera il bersaglio.
Cambiare la prima sottrazione di 52 in una sottrazione di 53 seguita
da una somma di 1 ha richiesto 2420 ms in una singola ricompilazione.
Su due revisioni profilate la lettura a canali pronti impiega 160 ms,
la prova del sorgente 612 ms e la generazione con riscontro 1607 ms.
Per queste dimensioni la ricostruzione dell’intera immagine domina il costo.

Su questo ingresso due domande superano il milione di caratteri e una terza
ne contiene 96 222. Tutte superavano il precedente limite di 65 536 caratteri
per domanda. La [tabella incrementale](verifica.md#quando-due-controlli-possono-condividere-una-risposta)
ora limita lo spazio complessivo. Il generatore e il lettore indipendente
aggiungono le posizioni dei risultati di ciascun figlio una volta sola.
Nel gruppo di prova i figli di un padre restituiscono 54 × 128 = 6 912 parole.
Ricostruire il prefisso a ogni ripresa richiedeva 128 × (1 + … + 54) = 190 080
nomi per padre anche nel solo calcolo delle posizioni dopo i ritorni.
Adesso bastano 6 912 aggiunte per ciascuna delle due letture.

Abbiamo alternato due copie isolate con gli stessi nuclei. Per ciascuna coppia
abbiamo invertito l’ordine delle versioni e modificato il commento di revisione.
Sul gruppo di 16 funzioni abbiamo alternato anche `- 52` e `- 53 + 1` nella
prima funzione. Su [quadrato](../esempi/quadrato.tale) abbiamo aggiunto e tolto
`+ 0` nel corpo. Per la guardia è cambiato soltanto il commento. Ogni sessione
ha scartato tre coppie, poi ha misurato venti coppie da prima della scrittura
alla conferma di pubblicazione. Il p95 è il diciannovesimo tempo ordinato.

| Programma | Mediana prima → dopo (ms) | p95 prima → dopo (ms) |
|---|---:|---:|
| 16 funzioni | 3 163,69 → 1 162,67 | 3 942,77 → 1 495,22 |
| Quadrato, prima serie | 29,39 → 27,74 | 31,83 → 59,50 |
| Quadrato, seconda serie | 31,45 → 28,56 | 50,58 → 54,26 |
| Quadrato, terza serie | 36,19 → 33,63 | 56,83 → 43,70 |
| Guardia, prima serie | 28,74 → 29,17 | 55,22 → 36,34 |
| Guardia, seconda serie | 29,98 → 30,08 | 49,81 → 38,72 |
| Guardia, terza serie | 31,38 → 31,21 | 69,06 → 65,40 |

Con `codesign --verify --strict` abbiamo controllato ogni firma fuori dal tempo
misurato e confrontato i file byte per byte fra versioni. Il quadrato di 3
ha dato 9, la guardia su 10 ha dato 10 e il gruppo su 1 ha restituito 2 e
127 zeri. Il p95 del gruppo è sceso del 62,1% e resta sopra 100 ms. Sul
quadrato la mediana diminuisce in tutte le serie ma il p95 sale in due
serie su tre. Le richieste di un modello concreto continuano a raggiungere
Z3 a ogni revisione.

### Quanto incide la lettura delle istruzioni ARM64?

Il lettore ora confronta le istruzioni nella stessa vista a parole di 32 bit
usata per i salti. Controlla il confine del corpo prima di ogni confronto.
Se una parola è diversa da quella attesa, indica la posizione della parola
errata prima di avanzare. Il generatore usa gli stessi registri di prima.

Abbiamo ripetuto il confronto a coppie per il quadrato e per le 16 funzioni
con le correzioni alla sessione continua e al lettore. Su venti revisioni
dopo tre di avvio, dal salvataggio alla conferma della firma, il quadrato
passa da 27,36 a 27,16 ms di mediana e da 32,82 a 30,10 ms al p95.
Le 16 funzioni passano da 950,94 a 936,80 ms di mediana e da 1 116,37 a
1 068,61 ms al p95. Ogni coppia ha prodotto file identici con firma valida
e gli stessi risultati. I tempi comprendono l’intera compilazione.

## Quanto costa firmare una guardia ricorsiva o una cornice estesa?

Su Apple Silicon abbiamo cambiato un commento, avviato `./talec fonte.tale -o eseguibile`
e fermato il cronometro al ritorno del comando. Dopo una prima esecuzione
di avvio, per ciascun sorgente abbiamo ordinato venti tempi. Il p95 è il
diciannovesimo. Dopo ogni misura abbiamo verificato la firma ed eseguito
il programma. Altre prove giravano sullo stesso Mac durante la serie.

| Sorgente | Mediana | p95 | Immagine firmata |
| --- | ---: | ---: | ---: |
| [Interi con guardia e delega](../prove/test_induzione_guardie.py), ingresso 10 | 362,4 ms | 423,4 ms | 33 104 byte |
| [Tre risultati da 128 parole](../prove/test_ricorsione_composta.py), profondità iniziale 1 | 384,9 ms | 438,6 ms | 33 104 byte |

In queste misure con avvio separato la CPU esegue le visite
in ordine perché ciascuna decisione può leggere gli esiti precedenti.
Per la [cornice estesa](memoria.md) il caricamento del passo in `x26`
avviene una sola volta. I confronti e gli spostamenti conservano una
istruzione ciascuno. Oltre l’indice 4095 ogni accesso richiede anche
una o due istruzioni per costruire lo spostamento in byte.

## Quanto costa far avanzare il lettore in TALE?

Su Apple M4 abbiamo isolato il passaggio a `ruoli`, `delimitatori`, `confini`
e [fasi](../compilatore/fasi.tale). La base usa già l’arena e le richieste
native. Un processo nuovo parte con una cartella vuota. I canali pronti
riusano gli strumenti nella stessa sessione. In entrambi i casi il tempo
comprende la scrittura, la verifica del programma, il riscontro e la firma.
I due carichi sono `quadrato` e la funzione `scegli` con 24 casi descritti
nella [misura degli atomi](#quanto-costano-gli-atomi-e-i-nodi-impliciti-fino-alla-firma).
Entrambi percorrono i tre nuovi lotti. Il nastro dei confini si apre alla
prima lettura di un modulo composto.

| Sorgente | Condizione | Mediana prima → dopo (ms) | p95 prima → dopo (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 1 203,45 → 1 338,08 | 1 835,09 → 2 087,09 |
| 24 casi | Processo nuovo | 1 192,51 → 1 356,71 | 1 635,43 → 1 978,71 |
| quadrato | Canali pronti | 68,25 → 69,49 | 115,77 → 117,79 |
| 24 casi | Canali pronti | 69,10 → 74,53 | 76,56 → 104,06 |

Con altre prove in esecuzione, abbiamo alternato venti coppie per riga
dopo cinque coppie di riscaldamento. Il p95 è il diciannovesimo valore
ordinato. In questa serie la mediana al primo avvio sale dell’11,19% e
del 13,77%. Il carico concorrente limita la precisione della stima. Le cento
coppie, incluse quelle di riscaldamento, hanno prodotto file identici per
ciascuna variante. Abbiamo verificato le firme e gli esiti fuori tempo.

Il passo `fasi` usa quattro parole in ingresso e due in uscita. Le 490 righe
occupano 15 680 e 7 840 byte. Il processo di avvio esegue il lotto una volta.
Il codice ARM64 conserva i registri del profilo a lotti e passa i due interi
del risultato nella stessa riga. La scelta del ramo segue la parola corrente
e il livello del chiamante. Il lavoro sui nuclei indipendenti si sovrappone
sulla CPU. I trasferimenti e l’avvio di un secondo esecutore vettoriale
inciderebbero su poche centinaia di decisioni per sessione.

## Quanto si recupera all’avvio con un lotto per nucleo?

Abbiamo cronometrato dalla scrittura del sorgente alla pubblicazione
firmata, sullo stesso Apple M4 con Python 3.9.6. Il confronto usa tre copie
private dello stesso compilatore, tutte con la stessa [arena](../compilatore/arena.tale).
La prima usa la lettura precedente al trasferimento degli atomi e dei nodi
impliciti. La seconda usa i due nuclei con richieste singole e riuso per
lettura. La terza costruisce le [due tabelle](catena.md#come-si-riusa-una-decisione-del-lettore)
e apre in anticipo i canali dei nodi e dell’arena.

| Sorgente | Avvio | Mediana precedente → singole → lotti (ms) | p95 precedente → singole → lotti (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 646,06 → 701,27 → 524,48 | 775,98 → 815,51 → 630,81 |
| 24 casi | Processo nuovo | 649,92 → 793,93 → 556,00 | 770,54 → 897,36 → 688,19 |
| quadrato | Canali pronti | 31,30 → 31,35 → 31,53 | 65,73 → 58,43 → 49,38 |
| 24 casi | Canali pronti | 48,87 → 49,03 → 44,94 | 82,93 → 81,68 → 71,67 |

Con un processo nuovo il p95 migliora del 22,65% e del 23,31% rispetto agli
scambi singoli. Rispetto al lettore precedente al trasferimento il guadagno
è del 18,71% e del 10,69%. Entro ciascuna terna a processo nuovo i lotti
battono le richieste singole 40 volte su 40 e il lettore precedente 38 volte
su 40. A canali pronti la mediana di `quadrato` cresce di 0,18 ms rispetto
agli scambi singoli. I lotti vincono 12 coppie su 20 per `quadrato` e 10 su
20 per i 24 casi. La dispersione impedisce di attribuire alle tabelle un
guadagno sistematico a caldo. I due p95 restano sotto 100 ms.

Abbiamo usato gli stessi due sorgenti descritti nella sezione successiva.
Per ogni riga abbiamo ruotato i sei ordini delle tre versioni, scartato
cinque terne e misurato venti terne. Il p95 è il diciannovesimo valore
ordinato. All’avvio della misura erano in esecuzione altre tre suite di prova.
Il confronto vale entro questa serie. Il processo nuovo ricostruisce tutti
i nuclei in una cartella vuota. A canali pronti si riusa `strumenti()` e si
ripetono le prove del programma a ogni modifica. Fuori dal cronometro, per
tutte le cento terne incluse quelle di riscaldamento, abbiamo controllato
le firme con `codesign --verify --strict`, i risultati e l’identità dei file
firmati a parità di sorgente.

Il comando affianca al lavoro sull’immagine di avvio fino a quattro lavori
per gli altri nuclei. I processi dei due lotti terminano appena hanno
restituito le risposte. Il codice ARM64, gli ingressi in pila, i registri
e le istruzioni per riga coincidono con quelli delle richieste singole.
Le 1134 decisioni occupano 18 144 byte in uscita e i sette schemi 448.
Il ciclo scalare riusa il protocollo su CPU. La piccola tabella e i percorsi
diversi fra ruoli rendono dominante il costo di preparare un altro esecutore
vettoriale o di trasferire i dati a GPU o Neural Engine.

Su 55 sorgenti ammessi le tre versioni hanno dato gli stessi alberi con
coordinate e lo stesso materiale di ingresso. Per i 38 programmi fra esempi
e varianti del carico abbiamo confrontato anche obblighi e immagini prima
della firma. Quattro variazioni di `esamina` hanno dato le stesse diagnosi.
Abbiamo duplicato un caso, superato il limite negativo di 64 bit, lasciato
un segno senza numero e troncato la somma del soggetto.

## Quanto costano gli atomi e i nodi impliciti fino alla firma?

Su Apple M4 abbiamo confrontato due copie isolate di `3de0c9c`. La seconda
aggiunge [atomi](../compilatore/atomi.tale), [impliciti](../compilatore/impliciti.tale)
e il collegamento al lettore. Il cronometro parte dalla scrittura del file e
si ferma dopo la pubblicazione firmata. Per ogni riga abbiamo alternato
l’ordine, scartato cinque coppie e misurato venti coppie. Il p95 è il
diciannovesimo tempo in ordine crescente.

| Sorgente | Preparazione | Mediana prima → dopo (ms) | p95 prima → dopo (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 420,75 → 467,14 | 474,16 → 547,28 |
| 24 casi | Processo nuovo | 444,03 → 548,20 | 533,80 → 640,32 |
| quadrato | Canali pronti | 29,14 → 29,07 | 29,74 → 29,97 |
| 24 casi | Canali pronti | 30,89 → 31,07 | 58,40 → 64,45 |

Con `./talec fonte.tale -o fonte` ogni processo ricostruisce, verifica e firma
anche i due nuovi nuclei. Con `strumenti()` aperto ogni modifica ripete prove,
generazione, riscontro e firma del programma. La mediana a canali aperti varia
meno dell’1%. Il costo cresce soprattutto al primo avvio.

In [quadrato](../esempi/quadrato.tale) si alternano `lato * lato` e
`lato * lato + 0`. La funzione `scegli(indice: Intero)` garantisce un risultato
fra 0 e 24. Un `esamina` restituisce l’indice nei casi da 1 a 24 e zero
altrimenti. Solo il caso 19 alterna `19` e `19 + 0`. Fuori dal tempo misurato
abbiamo verificato le firme, l’identità dei file fra le due copie e gli esiti
per il lato 19 e per gli indici 0, 1, 19, 24 e 25.

Abbiamo poi isolato il costo degli scambi fra lettore e nuclei. Entrambe le
copie di questa seconda serie eseguono i due nuovi nuclei TALE. La prima
li prepara alla prima richiesta, invia ogni decisione e usa il selettore
ordinario per le riduzioni. La seconda anticipa la preparazione di `atomi`,
`impliciti` e `nodi`, usa il [canale breve e il riuso per lettura](catena.md#come-si-riusa-una-decisione-del-lettore).
La procedura è la stessa. I tempi di partenza diversi fra le due serie
richiedono di confrontare le copie entro ciascuna serie.

| Sorgente | Preparazione | Mediana diretta → ottimizzata (ms) | p95 diretto → ottimizzato (ms) |
|---|---|---:|---:|
| quadrato | Processo nuovo | 723,33 → 637,09 | 879,07 → 758,79 |
| 24 casi | Processo nuovo | 830,84 → 589,36 | 1 028,00 → 827,08 |
| quadrato | Canali pronti | 48,20 → 50,29 | 94,42 → 99,39 |
| 24 casi | Canali pronti | 33,20 → 31,94 | 64,03 → 50,82 |

Con 24 casi il lettore chiede una sola volta lo schema del confronto e
della scelta. A canali pronti il p95 scende di 13,21 ms su questo programma
e sale di 4,97 ms su `quadrato`. I due percorsi generano le stesse istruzioni
ARM64. Il collegamento dei figli dipende dalle decisioni del lettore e rimane
scalare sulla CPU.

## Quanto costa preparare le precedenze?

Con [quadrato](../esempi/quadrato.tale) abbiamo misurato la preparazione
del [lotto degli operatori](../compilatore/precedenza.tale). In sei avvii
strumentati, la mediana della costruzione dell’immagine con riscontro era
1,29 ms. La dimostrazione richiedeva 45,64 ms in parallelo. La pubblicazione
con firma e controllo richiedeva 48,91 ms. L’apertura del canale durava
2,83 ms e lo scambio fino alla prima risposta completa altri 33,78 ms.
Queste durate si sovrappongono a quelle del lettore di avvio.

Ora il compilatore esegue il lotto appena ha verificato e firmato `precedenza`,
mentre prepara il lettore. La lettura del modulo attende la tabella completa.
Anche i nuclei con una sola funzione usano [un processo Z3 con contesti
separati](verifica.md#quando-due-controlli-possono-condividere-una-risposta).
La stessa scelta vale per la compilazione nativa di una funzione isolata
senza scansione, catena o ricorsione sospesa.
Il comando carica l’interprete e gli strumenti di confronto dei lotti solo
quando l’operazione li richiede.

Su Apple M4 arm64, macOS 27.3.1 e Python 3.9.6 abbiamo confrontato due copie
isolate che differiscono solo in `comando.py` e `dimostra.py`. Entrambe calcolano
in TALE la precedenza e il livello minimo a destra. A ogni scrittura il corpo
alterna `lato * lato` e `lato * lato + 0` con lo stesso contratto. Il tempo
comprende la scrittura e termina alla pubblicazione firmata. Per ogni serie
abbiamo scartato cinque coppie e alternato l’ordine per 30 coppie misurate.
Il p95 è il ventinovesimo valore in ordine crescente.

| Serie | Mediana processo nuovo (ms) | p95 processo nuovo (ms) | Mediana canali pronti (ms) | p95 canali pronti (ms) |
|---|---:|---:|---:|---:|
| 1 | 441,49 → 391,07 | 721,00 → 669,53 | 62,89 → 53,27 | 92,66 → 72,95 |
| 2 | 360,27 → 327,57 | 426,66 → 397,99 | 54,99 → 43,42 | 106,85 → 87,98 |
| 3 | 347,22 → 328,94 | 387,17 → 374,82 | 56,30 → 40,21 | 74,89 → 80,08 |

Con processo nuovo ogni comando ricostruisce anche i nuclei. A canali pronti
ogni processo mantiene aperto `strumenti()` e riusa la tabella delle precedenze.
Il canale di `precedenza` si chiude appena termina lo scambio iniziale.
Ogni modifica ripete lettura, prova, generazione, riscontro e firma.
Fuori dal tempo misurato abbiamo controllato ogni firma
con `codesign --verify --strict` e il risultato 361 per il lato 19. I file
firmati coincidono byte per byte per ogni coppia. Abbiamo confrontato anche
gli alberi e gli obblighi dei moduli del compilatore e delle due versioni di
`quadrato`. Coincidono anche le immagini prima della firma per `quadrato` e
`precedenza`. Le modifiche riguardano il comando e la verifica. Il generatore
usa lo stesso percorso ARM64 e le stesse istruzioni per la stessa variante.

Nella terza serie a canali pronti il p95 aumenta di 5,19 ms. Il peggiore
dei tre p95 scende da 106,85 a 87,98 ms. Il risultato riguarda questa
funzione su una macchina locale. La dispersione fra le serie richiede altre
misure per valutare carichi più ampi e l’obiettivo generale di 100 ms.

## Quanto si risparmia alla prima compilazione Unicode?

Abbiamo ripetuto il [carico di otto funzioni](#quanto-costa-il-ciclo-nfc-fino-alla-firma)
sullo stesso Apple M4 con 20 coppie alternate per grafia e modalità, dopo
una coppia di riscaldamento. Il cronometro include la scrittura del sorgente
e termina alla pubblicazione firmata. Il p95 è il diciannovesimo valore
in ordine crescente. Per ogni avvio nuovo il comando
`./talec scegli.tale -o scegli` ricostruisce, dimostra, riscontra e firma
i nuclei richiesti in una cartella temporanea vuota. La seconda serie tiene
aperti i canali in `strumenti(anticipa_unicode=True)` per tutta la sessione.

| Avvio | Grafia | Mediana prima → dopo (ms) | Guadagno | p95 prima → dopo (ms) | Guadagno |
|---|---|---:|---:|---:|---:|
| Nuovo | ASCII | 630,85 → 415,69 | 34,11% | 699,25 → 468,61 | 32,98% |
| Nuovo | NFC | 937,04 → 591,18 | 36,91% | 1 179,92 → 656,44 | 44,37% |
| Nuovo | NFD | 1 241,95 → 583,92 | 52,98% | 1 373,90 → 641,79 | 53,29% |
| Già avviato | ASCII | 290,52 → 109,47 | 62,32% | 375,13 → 166,72 | 55,56% |
| Già avviato | NFC | 283,01 → 104,13 | 63,21% | 324,78 → 125,11 | 61,48% |
| Già avviato | NFD | 279,00 → 107,26 | 61,55% | 304,94 → 123,44 | 59,52% |

Le copie partono dalla stessa revisione con il ciclo NFC già attivo.
Il confronto isola i cambi a `comando`, `unicode`, `dimostra`, `registri`,
`macchina` e `riscontro` dalle modifiche concorrenti alla lingua. Il carico
ripete sia tratti Unicode sia formule di confronto. L’ASCII misura quanto
incidono le ottimizzazioni comuni. Con processo nuovo la distanza fra NFD e
NFC scende da 304,91 ms a −7,26 ms. Le misure sono troppo disperse per
ordinare con sicurezza le due grafie dopo la modifica. Il p95 incrementale
rimane sopra la soglia di 100 ms.

Il lettore invia al [nastro UTF-8](../tale/unicode.py) una volta ciascun
tratto multibyte distinto. In NFD, la base e l’accento grave senza ulteriori
segni passano direttamente per il contratto di `unicode`. Un gruppo con
più segni, una base che richiede espansione o un ordine da correggere può
richiedere altre immagini. Le [prove differenziali](../prove/test_equivalenza_unicode.py)
controllano anche il percorso generale. Su questo carico le celle di quattro
interi occupano 32 byte ciascuna. Ridurre il loro numero elimina trasferimenti
e istruzioni ARM64. Il ciclo dipende dalla posizione appena letta. La CPU
gestisce direttamente le decisioni e i canali, senza trasferire i dati a GPU
o Neural Engine.

La preparazione dei nuclei riutilizza il processo Z3 con contesti indipendenti.
La prova dei campi del lotto Unicode con 17 ingressi e nove uscite richiede
una mediana di 61,3 ms contro 175,3 ms in dieci coppie a processi alternati.
Sul programma di prova si condividono anche le
[domande identiche](verifica.md#quando-due-controlli-possono-condividere-una-risposta)
fra funzioni. Ogni obbligo rimane nel piano. La nuova lettura, la dimostrazione,
l’emissione dell’immagine, il riscontro e la firma finale si ripetono per
ogni modifica.

A cronometro fermo abbiamo verificato le firme e confrontato tutti i byte
degli eseguibili per la stessa scelta fra versioni e grafie. In tutte le 126
coppie, comprese quelle di riscaldamento, con gli argomenti 7 e 3 i due
confronti hanno restituito rispettivamente 7 e 3. Con compilatore avviato
coincidono anche alberi, piani di prova e immagini prima della firma. I valori
delle serie storiche seguenti provengono da esecuzioni distinte.

## Quanto costa il ciclo NFC fino alla firma?

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo confrontato la
vista Unicode precedente con il [decodificatore](../compilatore/utf8.tale)
e i tre passi di normalizzazione sul nastro. Le due copie isolate differiscono
solo nei sorgenti di questi passi, nel profilo nativo e nella loro integrazione.
Per ogni grafia e modalità abbiamo scartato una coppia di riscaldamento e
alternato l’ordine delle due versioni per 20 coppie. Il p95 è il diciannovesimo
tempo in ordine crescente.

Il sorgente contiene otto funzioni con 24 assegnazioni ciascuna. A ogni giro
cambiano il numero nei commenti e il confronto fra due interi (`>=` o `<`).
In ASCII occupa 36 105 o 35 913 byte. Le 1 176 occorrenze di `à` aggiungono
1 176 byte in NFC e 2 352 in NFD rispetto alla variante con `a`.

| Avvio | Grafia | Mediana prima → dopo (ms) | Variazione | p95 prima → dopo (ms) | Variazione |
|---|---|---:|---:|---:|---:|
| Nuovo | ASCII | 494,39 → 502,86 | +1,71% | 505,60 → 550,39 | +8,86% |
| Nuovo | NFC | 594,34 → 719,37 | +21,04% | 611,87 → 774,89 | +26,64% |
| Nuovo | NFD | 590,93 → 981,35 | +66,07% | 615,66 → 1 021,44 | +65,91% |
| Già avviato | ASCII | 232,07 → 230,12 | −0,84% | 239,80 → 255,54 | +6,56% |
| Già avviato | NFC | 241,18 → 235,66 | −2,29% | 244,52 → 264,90 | +8,33% |
| Già avviato | NFD | 242,90 → 239,05 | −1,58% | 245,33 → 263,89 | +7,56% |

Il cronometro parte dalla scrittura del sorgente e termina dopo la firma.
Ogni processo nuovo esegue `./talec scegli.tale -o scegli`, inclusi i controlli
e le firme dei nuclei necessari. La seconda misura tiene aperti i canali di
`strumenti(anticipa_unicode=True)` in ciascuna versione. Ripete lettura,
dimostrazione, generazione, riscontro e pubblicazione a ogni modifica.
Abbiamo confrontato anche alberi, obblighi e immagini prima della firma in
questa modalità. A cronometro fermo abbiamo controllato le firme, l’identità
dei binari per la stessa scelta fra versioni e grafie e i risultati 7 e 3
con gli argomenti 7 e 3.

Con i nuclei già pronti il risparmio mediano è di 5,52 ms su NFC e 3,85 ms
su NFD. L’aumento del p95 in tutte le serie lascia aperto l’obiettivo di
100 ms. Con un processo nuovo la grafia decomposta richiede anche il nucleo
di composizione. Il costo iniziale si ripete a ogni comando.

## Quanto cambia il tempo fino alla firma con la vista Unicode in TALE?

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo isolato due
copie del compilatore. Entrambe partono dalla stessa versione del lettore
con coordinate. La seconda usa il [passo Unicode](../compilatore/unicode.tale)
e sovrappone i controlli indipendenti. Le modifiche concorrenti alle firme
miste e alla ricorsione restano fuori dalle due copie.

Per ogni grafia abbiamo scartato una coppia di riscaldamento e alternato
l’ordine dei comandi per 20 coppie. Il tempo inizia con la scrittura del
sorgente e termina al ritorno di `./talec scegli.tale -o scegli` in un processo
nuovo. Comprende dimostrazioni, riscontro ARM64, firme dei nuclei necessari
e firma del programma. Dopo ogni coppia abbiamo verificato le firme con
`codesign --verify`, confrontato i byte e provato gli argomenti 7 e 3.
Le due varianti restituiscono rispettivamente 7 e 3. La stessa scelta produce
il medesimo eseguibile firmato in entrambe le versioni e nelle tre grafie.

Otto funzioni con 24 legami ciascuna confrontano `quantità >= limite` oppure
`quantità < limite`. Ogni legame ha un commento. Con `>=` le dimensioni sono
36 105 byte in ASCII, 37 281 in NFC e 38 457 in NFD. Con `<` si risparmiano
192 byte. Per ASCII sostituiamo `à` con `a`. Il p95 è il secondo valore più alto.

| Sorgente | Mediana prima → dopo (ms) | Variazione | p95 prima → dopo (ms) | Variazione |
| --- | ---: | ---: | ---: | ---: |
| ASCII | 551,74 → 464,53 | −15,81% | 559,90 → 500,56 | −10,60% |
| NFC | 553,05 → 541,47 | −2,10% | 565,91 → 556,54 | −1,65% |
| NFD | 551,98 → 542,57 | −1,70% | 561,96 → 561,93 | −0,01% |

Il percorso ASCII evita il nuovo canale, quindi il suo risparmio viene
dalla sovrapposizione delle prove e del riscontro. Su Unicode il secondo
nucleo richiede anche costruzione, firma e trasferimenti. Il beneficio
mediano residuo è di 11,58 ms in NFC e 9,41 ms in NFD. Al p95 in NFD la
differenza di 0,03 ms è trascurabile. L’obiettivo di 100 ms al p95 resta aperto.
Il riscontro dei blocchi, delle chiamate e del lotto usa processi Z3
indipendenti. Il piano conserva l’ordine delle formule. Un esito inconcluso o falso
impedisce la firma.

## Quanto costa calcolare le coordinate in TALE?

Abbiamo confrontato il lettore a intervalli con lo stesso lettore che riceve
anche [riga e colonna](verifica.md#come-si-contano-righe-e-colonne). Su Apple M4
abbiamo isolato le modifiche alla scansione in due copie del compilatore.
Per ciascun carico abbiamo alternato l'ordine per 20 coppie dopo il riscaldamento.
Otto funzioni con 24 legami ciascuna confrontano `quantità >= limite` oppure
`quantità < limite`. Ogni legame ha un commento. Variamo la grafia di `à`
fra composta (NFC), separata (NFD) e semplice `a` (ASCII). Con `>=` i file
occupano rispettivamente 37 281, 38 457 e 36 105 byte.

La lettura parte dai byte e termina con l'albero tipato a compilatore pronto.
La misura fino alla firma comprende la scrittura, un nuovo processo
`./talec scegli.tale -o scegli`, le dimostrazioni, il riscontro e la firma.
Per ciascuna variante le due versioni hanno prodotto eseguibili firmati
identici. Con gli argomenti 7 e 3 abbiamo verificato anche i risultati 7 e 3.

| Percorso | Grafia | Mediana prima → dopo (ms) | Variazione | 95º percentile prima → dopo (ms) |
| --- | --- | ---: | ---: | ---: |
| Lettura | NFC | 19,23 → 12,88 | −33,03% | 19,88 → 16,42 |
| Lettura | NFD | 19,80 → 14,26 | −27,98% | 21,01 → 21,60 |
| Lettura | ASCII | 10,58 → 11,33 | +7,07% | 10,98 → 15,62 |
| Modifica fino alla firma | NFC | 504,26 → 556,15 | +10,29% | 561,16 → 598,74 |
| Modifica fino alla firma | NFD | 495,98 → 551,21 | +11,14% | 555,59 → 560,52 |
| Modifica fino alla firma | ASCII | 506,05 → 551,75 | +9,03% | 606,67 → 644,71 |

La singola richiesta per 3 665 unità riceve 35 060 byte contro 20 392.
Riutilizzando la risposta, la mediana del solo lessico scende da 8,34 a
1,20 ms in NFC, da 8,45 a 1,28 ms in NFD e da 1,28 a 1,10 ms in ASCII.
Sul testo ASCII il risparmio di 0,18 ms non copre il lavoro aggiuntivo della
scansione e del trasferimento. A ogni nuovo processo si verificano anche le
formule per i contatori e la scrittura dei campi ARM64. Su tutti e tre i
carichi il tempo fino alla firma cresce.

## Quanto si guadagna leggendo spazi, commenti e operatori in TALE?

Su Apple M4 abbiamo isolato due copie del compilatore. La prima usa il
lettore a intervalli con parole chiave e la seconda la [scansione con
separatori](../compilatore/avvio.tale). Le modifiche concorrenti alla
ricorsione sono escluse da entrambe. Il carico contiene otto funzioni
con 24 legami ciascuna. In una variante ciascuno dei 192 legami usa
`se testa >= coda e testa != coda`, nell’altra sostituiamo `>=` con `<`.
Confrontiamo il sorgente senza commenti e lo stesso testo con un commento
finale per legame. Per esempio `// Ramo 3 nel modulo: se coda <= testa o testa == coda, controlla il prefisso.`

Dopo una coppia di riscaldamento abbiamo alternato l'ordine per 20 coppie
per carico. Il lettore pronto va dai byte all'albero tipato. La modifica fino
alla firma comprende la scrittura, l'avvio di un nuovo `talec`, le dimostrazioni,
la generazione, il riscontro e la firma. I valori sono **mediana / p95 in
millisecondi**. Il p95 è il secondo tempo più alto. L'albero, i byte prima
della firma e i programmi firmati coincidono. Con gli argomenti `7 3`
otteniamo 7 oppure 3 su entrambe le versioni.

| Misura | Intervalli e parole | Separazione TALE | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura con commenti | 9,570 / 9,740 | 9,056 / 9,440 | −5,37% | −3,08% |
| Lettura senza commenti | 9,447 / 9,829 | 9,109 / 9,503 | −3,57% | −3,32% |
| Modifica fino alla firma con commenti | 541,923 / 595,238 | 553,382 / 609,500 | +2,11% | +2,40% |
| Modifica fino alla firma senza commenti | 545,626 / 578,755 | 543,448 / 588,712 | −0,40% | +1,72% |

Il nucleo pronto risparmia fra 0,34 e 0,51 ms sul passaggio all'albero.
Il p95 fino alla firma aumenta su entrambi i carichi e supera l'obiettivo
di 100 ms. La variante con `>=` riceve ora 20 392 byte in una sola risposta
per entrambi i carichi, compresa l'intestazione. Prima ne riceveva 21 224
con commenti e 8 936 senza. Anche i segni occupano spazio nel canale.
Le due varianti con `>=` inviano rispettivamente 31 969 e 16 497 byte
di sorgente, oltre ai quattro byte di intestazione.

Il [passo](../compilatore/separa.tale) usa registri interi della CPU.
Il primo confronto decide se leggere un altro byte. Un salto evita la
lettura oltre la fine e il ramo dei commenti valuta solo il confine LF.
La coppia di confronto è lunga al massimo due byte. NEON richiederebbe una
coda scalare e il recupero del primo separatore. Il passo successivo dipende
dal byte rifiutato, quindi distribuire blocchi fra thread, GPU o Neural Engine
richiederebbe ricomporre i commenti, le coppie e i nomi a cavallo dei confini.
La prova dei quattro moduli privati può invece procedere su CPU in parallelo.

## Quanto costa riconoscere una parola durante la lettura del nome?

Su Apple M4 abbiamo confrontato due copie isolate della stessa versione del
compilatore con e senza il [dizionario di TALE](../compilatore/avvio.tale).
Le modifiche contemporanee alla ricorsione sono escluse da entrambe le copie.
Ogni variante legge lo stesso programma in otto funzioni. Nel primo carico
ciascuna funzione contiene 32 legami del tipo
`sia dato1 = se testa >= coda { dato0 } altrimenti { coda }`. Nel secondo
ciascuna contiene 128 legami fra nomi e una sola scelta finale. A ogni coppia
cambiamo `>=` in `<` o viceversa e invertiamo l'ordine dei compilatori.

Dopo il riscaldamento misuriamo 20 coppie per carico su macOS 27.3.1,
Python 3.9.6 e Z3 5.5.0. La lettura va dai byte del documento all'albero
tipato con il nucleo pronto. La misura fino alla firma parte dalla scrittura
del sorgente, apre un nuovo `talec`, dimostra i contratti, rilegge l'immagine
e firma. A parte controlliamo gli alberi, il testo macchina prima della firma,
l'identità degli eseguibili firmati e i risultati 7 e 3 con gli argomenti
`7 3`. La tabella riporta la mediana e il secondo tempo più alto in millisecondi.

| Carico | Intervalli | Codici TALE | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura di 256 scelte | 9,816 / 10,642 | 8,761 / 9,258 | −10,75% | −13,00% |
| Lettura di 1 024 legami | 6,119 / 6,256 | 5,131 / 5,346 | −16,14% | −14,55% |
| Modifica fino alla firma, 256 scelte | 497,091 / 543,742 | 541,640 / 559,363 | +8,96% | +2,87% |
| Modifica fino alla firma, 1 024 legami | 460,782 / 502,986 | 494,509 / 503,995 | +7,32% | +0,20% |

Il nucleo già avviato risparmia circa un millisecondo per documento.
Con un nuovo processo il costo delle prove e della costruzione del nucleo
si ripete per ogni compilazione. Il tempo fino alla firma cresce in entrambi
i casi. Il p95 rimane sopra l'obiettivo di 100 ms.

Per i due carichi restano una richiesta e rispettivamente 8 680 e 12 936
byte di risposta, intestazione compresa. Un codice con posizione occupa
quanto i due estremi del nome. Nel lettore ASCII il codice evita di copiare
la grafia e di ricercarla fra le riservate. Il nuovo lettore usa anche
l'indice per byte e consuma direttamente i segni adiacenti ai nomi.
Il confronto misura insieme queste modifiche al lessico.

L'immagine di avvio prima della firma cresce da 32 a 96 KiB. I 64 KiB
aggiuntivi permettono una sola lettura indicizzata per byte consumato.
La riga successiva dipende dalla precedente. Su questo carico scalare una
tabella residente e uno stato in registro evitano il confronto parallelo con
47 grafie di lunghezza diversa. Il separatore decide quando emettere il
codice. Un confronto vettoriale su più byte richiederebbe protezioni di fine
vista e una seconda gestione del separatore. CPU e nucleo comunicano una
sola volta per file, senza trasferire la tabella a GPU o Neural Engine.

## Quanto si guadagna inviando solo gli intervalli?

Sul modulo da 1 024 legami la risposta di [avvio](../compilatore/avvio.tale)
scende da 421 008 a 12 936 byte, **il 96,93% in meno**. Il lettore riceve
3 233 intervalli da quattro byte e il conteggio iniziale. Il nucleo legge
sempre gli stessi 26 313 byte nella variante con `>=`. Una richiesta copre
ancora l’intero documento. Nella variante con `<` la risposta passa da
420 880 a 12 936 byte. I campi, la fine inclusa e il marcatore decimale
sono descritti nel [protocollo](lingua.md#risposta-per-intervalli).

Per controllare il rallentamento originario abbiamo ripetuto a parte la
lettura dei soli nomi con tre lettori sullo stesso Mac. Il [lettore di avvio](../tale/modello.py)
della versione precedente usa Python per delimitare i nomi. Questo carico è
privo di letterali numerici, quindi quel percorso riproduce il lavoro della
regex anche con il nucleo pronto. Il secondo lettore usa la tabella completa
e il terzo gli intervalli. Abbiamo riscaldato le due varianti di ciascun
lettore, poi eseguito 60 terne scegliendo a rotazione tutti i sei ordini.
Per ogni terna i tre alberi devono coincidere. Le cifre indicano millisecondi.

| Lettura del modulo con 1 024 legami | Mediana | p95 |
| --- | ---: | ---: |
| Nomi delimitati in Python | 6,470 | 6,549 |
| TALE con una cella per byte | 8,797 | 8,925 |
| TALE con un intervallo per nome | **6,233** | **6,331** |

Gli intervalli riducono la mediana del **29,15%** rispetto alla tabella e del
**3,67%** rispetto al lettore Python. In ciascuna delle 60 terne il tempo degli
intervalli è stato il più breve. I valori iniziali differiscono dalla
[misura storica](#quanto-costa-leggere-gli-identificatori-in-tale) perché le
altre parti del compilatore sono avanzate. Abbiamo perciò ripetuto il
confronto in condizioni comuni.

### Che cosa cambia fino alla firma?

Il confronto completo parte dalla tabella con celle di sedici byte. Abbiamo usato gli
stessi quattro sorgenti e le stesse due varianti di ciascuno, in due copie
isolate su Apple M4 con macOS 27.3.1, Python 3.9.6 e Z3 5.5.0. Le modifiche
concorrenti estranee alla lettura sono comuni alle due copie. Dopo il
riscaldamento abbiamo alternato l’ordine di 20 coppie. Le colonne indicano
**mediana / p95 in millisecondi**. Il p95 è il secondo tempo più alto.

| Carico | Celle per byte | Intervalli | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura di due costanti | 0,3348 / 0,4152 | 0,2499 / 0,4193 | −25,37% | +0,99% |
| Lettura di 256 costanti lunghe | 3,2698 / 5,9755 | 2,4277 / 3,9183 | −25,75% | −34,43% |
| Lettura di 256 costanti brevi | 2,8023 / 5,8381 | 2,2278 / 3,9406 | −20,50% | −32,50% |
| Lettura di 1 024 legami | 10,4493 / 15,9989 | 7,6967 / 12,3008 | −26,34% | −23,11% |
| Modifica fino alla firma, due costanti | 293,0574 / 297,5712 | 292,1145 / 296,0695 | −0,32% | −0,50% |
| Modifica fino alla firma, 256 costanti | 291,4414 / 296,4240 | 292,4730 / 350,7575 | +0,35% | +18,33% |
| Modifica fino alla firma, 1 024 legami | 509,7266 / 512,5711 | 504,3742 / 514,1329 | −1,05% | +0,30% |

Con il nucleo pronto, il tempo comprende il passaggio dai byte all’albero
tipato. Due controlli fuori dal cronometro confrontano per entrambe le forme
l’albero con il lettore di avvio e il testo macchina prima della firma.
La modifica fino alla firma comprende la scrittura del sorgente, `talec -o`,
le prove, il riscontro e la firma locale. A ogni coppia abbiamo confrontato
anche gli eseguibili firmati e i risultati. Il modulo dei nomi usa `7 3` e
dà 7 con `>=` e 3 con `<`. I moduli con costanti ricevono 1 e scelgono
l’estremo positivo o negativo.

In queste 20 coppie la lettura dei nomi risparmia 2,75 ms per modulo. Il [lettore](../tale/modello.py)
usa direttamente i confini ASCII, salta i nomi già riconosciuti e conserva
le posizioni in parole immutabili più piccole. La cifra comprende tutte
queste modifiche. Con 256 costanti lunghe le risposte scendono da 207 888 a
7 260 byte per la versione con `>=`. Il [canale](../tale/canale.py)
trasferisce anche il valore per usare la costante senza una nuova richiesta.
I tempi fino alla firma variano fra carichi e rimangono sopra i 100 ms al p95.

Su ARM64 il cursore dipende dalla fine appena trovata. Il nucleo decide con
salti se depositare una parola, aggiungere il valore o avanzare senza scrivere.
Non replica più la stessa cella con un ciclo per byte. La CPU scalare esegue
il deposito del nome con una sola scrittura a 32 bit. Distribuire le posizioni
su NEON richiederebbe ricostruire gli intervalli che attraversano le corsie
e l’ordine dei risultati di lunghezza variabile. Per moduli fino a 64 KiB il
trasporto aggiuntivo verso GPU o Neural Engine pesa sul percorso di lettura.

## Quanto costa leggere gli identificatori in TALE?

Il lettore precedente delegava a TALE le costanti, una posizione alla volta,
e delimitava i nomi con una regex Python. Ora [avvio](../compilatore/avvio.tale)
legge nomi e costanti dallo stesso documento. Il [canale](../tale/comando.py)
restituisce una tabella con un’unica richiesta. Misuriamo insieme scansione,
trasporto e integrazione nel lessico.

Abbiamo confrontato due copie isolate su Apple M4, macOS 27.3.1, Python
3.9.6 e Z3 5.5.0. Stesse modifiche concorrenti nelle due copie, riscaldamento
iniziale e 20 coppie in ordine alternato. Ogni cella indica **mediana e p95**
in millisecondi. La lettura va dai byte all’albero con il nucleo pronto.
Il tempo fino alla firma comprende modifica sul disco, avvio di `talec`,
dimostrazioni, generazione, riscontro ARM64 e pubblicazione con `-o`.

| Carico | Prima | Con TALE | Mediana | p95 |
| --- | ---: | ---: | ---: | ---: |
| Lettura di due costanti | 0,1764 / 0,2337 | 0,1834 / 0,2458 | +3,97% | +5,21% |
| Lettura di 256 costanti lunghe | 5,383 / 11,436 | 3,214 / 4,097 | −40,31% | −64,17% |
| Lettura di 256 costanti brevi | 4,458 / 8,035 | 2,881 / 3,399 | −35,37% | −57,70% |
| Lettura di 1 024 legami senza costanti numeriche | 6,758 / 7,108 | 9,149 / 9,407 | +35,39% | +32,34% |
| Modifica fino alla firma, due costanti | 291,680 / 297,506 | 293,345 / 346,149 | +0,57% | +16,35% |
| Modifica fino alla firma, 256 costanti | 291,783 / 339,698 | 291,490 / 341,311 | −0,10% | +0,47% |

Abbiamo ripreso le costanti della [misura precedente](#quanto-costa-leggere-dal-sorgente).
Il carico dedicato ai nomi usa otto funzioni `scegli0`…`scegli7` con due
parametri `testa` e `coda`. Ogni funzione lega `dato0` a `testa` e poi
`dato1`…`dato127` al precedente. La scelta finale alterna `>=` e `<` fra
`dato127` e `coda`. Le due varianti occupano 26 313 e 26 305 byte. Gli
alberi e le immagini prima della firma coincidono fra le versioni. Per
entrambi i carichi compilati abbiamo anche confrontato gli eseguibili
firmati byte per byte e controllato l’uscita con argomento 1 a ogni coppia.

Con 256 costanti lunghe la tabella evita 257 richieste. Per la variante
con `>=` la risposta passa da 6 168 a 207 888 byte. Sul carico di soli nomi
il lettore precedente lavorava tutto in Python. Oggi la variante più lunga
trasferisce 26 317 byte e ne riceve 421 008. Il costo della tabella si vede
anche sui piccoli programmi. Il tempo complessivo fino alla firma resta
sopra il traguardo dei 100 ms al p95. Con venti campioni il p95 corrisponde
al secondo tempo più alto.

La CPU scalare usa un indice e si ferma sul primo separatore. L’uscita per
ogni prefisso influenza la base seguente. Il contratto distingue il primo
byte dalla coda, anche al limite del documento. Prima di scegliere NEON
occorre provare che le corsie successive al primo rifiuto non influiscano
sul risultato. GPU e Neural Engine richiederebbero altri trasferimenti per
moduli di al massimo 64 KiB.

## Quanto costa leggere dal sorgente?

Il confronto parte dal ciclo TALE che riceveva una costante già delimitata.
Il nuovo [lettore](../compilatore/avvio.tale) riceve il modulo una volta,
poi una posizione per costante. Ogni risposta comprende anche la posizione
del primo byte libero. Per la richiesta di posizione sul Mac usiamo una scrittura non
bloccante e `select` sui due canali di uscita. Se la risposta è parziale,
il [canale](../tale/canale.py) completa lo scambio entro la stessa scadenza.
La CPU scalare mantiene l’ordine fra prefissi e può arrestarsi sul separatore.
La dipendenza fra cifre e il costo di avviare un calcolo per poche decine di
byte favoriscono questo percorso rispetto a NEON, GPU e Neural Engine.

Su Apple M4, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo alternato
l’ordine di 20 coppie dopo il riscaldamento. La tabella riporta mediana
e 95º percentile in millisecondi. La lettura comprende la costruzione
dell’albero con il nucleo pronto. La compilazione comprende scrittura,
dimostrazioni, riscontro e firma. A ogni coppia gli eseguibili firmati
coincidono byte per byte e producono il risultato previsto con 1.

| Carico | Costante delimitata | Vista del modulo | Variazione della mediana |
| --- | ---: | ---: | ---: |
| Massimo positivo, 19 cifre isolate | 0,0275 / 0,0657 | 0,0325 / 0,1005 | +18,02% |
| 65 536 zeri isolati | 0,1593 / 0,2182 | 0,2247 / 0,2553 | +41,07% |
| Lettura di due costanti | 0,1634 / 0,2610 | 0,1749 / 0,2696 | +7,02% |
| Lettura di 256 costanti lunghe | 7,6936 / 11,0825 | 6,2281 / 8,3545 | −19,05% |
| Lettura di 256 costanti brevi | 6,2745 / 6,9007 | 4,4892 / 5,1560 | −28,45% |
| Modifica fino alla firma, due costanti | 340,2070 / 348,9260 | 339,3972 / 391,3460 | −0,24% |
| Modifica fino alla firma, 256 costanti | 374,6660 / 540,4151 | 366,9469 / 457,8191 | −2,06% |

Per [lo stesso programma](#quanto-costa-leggere-una-costante-intera) con 256
costanti il canale passa da 257 a 258 richieste. Con `>=` l’invio passa da
6 021 a 14 025 byte e la risposta complessiva da 4 112 a 6 168 byte.
Il messaggio comprende anche nomi, spazi e contratti. Per le costanti brevi
abbiamo scritto 256 righe `costante cN: Intero = D`, con N da 0 a 255 e D
uguale all’ultima cifra di N o di N + 1 a turni alterni. La funzione
`scegli(x: Intero)` restituisce `c0` e garantisce `risultato == c0`.

La lettura di 256 costanti beneficia delle richieste brevi. Il controllo
del separatore si paga su ogni cifra della costante isolata. Con sole due
costanti il caricamento aggiunge circa 11 µs alla mediana della lettura e
il p95 fino alla firma cresce del 12,16%. Con 256 costanti lunghe quel p95
scende del 15,28% e resta sopra il traguardo di 100 ms. Le variazioni
comprendono anche il cambio di attesa sul canale. Su 20 coppie il p95
corrisponde al secondo tempo più alto.

## Quanto costa il ciclo scritto in TALE?

Confronto fra il precedente ciclo di ingresso scritto a mano in ARM64 e il
[ciclo compilato da TALE](../compilatore/avvio.tale). Stesso Apple M4, macOS
27.3.1, Python 3.9.6 e Z3 5.5.0. Il profilo di firma e il controllo del flusso
sono comuni alle due copie isolate. Abbiamo usato la stessa versione del
lettore per le altre estensioni in sviluppo. La prima copia usa il riscontro
delle istruzioni del vecchio ciclo, la seconda rilegge l’albero delle
espressioni e ripete le prove di equivalenza sui confronti fra registri.

Mediana e 95º percentile in millisecondi su 20 coppie in ordine alternato
dopo il riscaldamento. La lettura diretta include lo scambio col processo
persistente. Il [carico di compilazione](#quanto-costa-leggere-una-costante-intera)
alterna i due confronti, con 272 o 271 byte per due costanti e 12 993 o
12 992 per 256. Gli alberi coincidono, le richieste restano 3 e 257.
Gli eseguibili firmati coincidono byte per byte e danno il valore atteso con 1.

| Carico | Ciclo precedente, mediana / p95 | Ciclo TALE, mediana / p95 | Variazione della mediana |
| --- | ---: | ---: | ---: |
| Massimo positivo di 19 cifre, nucleo pronto | 0,0363 / 0,0628 | 0,0380 / 0,0575 | +4,6% |
| 65 536 zeri, nucleo pronto | 1,104 / 1,250 | 0,181 / 0,316 | −83,6% |
| Lettura di due costanti | 0,160 / 0,330 | 0,157 / 0,228 | −2,0% |
| Lettura di 256 costanti | 7,261 / 9,403 | 7,336 / 9,058 | +1,0% |
| Modifica fino alla firma, due costanti | 290,029 / 345,424 | 290,718 / 342,080 | +0,2% |
| Modifica fino alla firma, 256 costanti | 291,058 / 295,487 | 290,884 / 296,061 | −0,1% |

Sul carico lungo il passo lascia a zero il prefisso per ogni zero iniziale,
evitando una chiamata privata. La relazione `dimostra` prova anche questo ramo.
Per la compilazione ordinaria le differenze nelle mediane sono inferiori
a un millisecondo. Il costo di dimostrare e firmare il nucleo a ogni avvio
mantiene il p95 oltre il traguardo dei 100 ms.

Il prefisso di una cifra serve alla successiva. La CPU scalare esegue un
passo alla volta. NEON, GPU e Neural Engine richiederebbero di combinare
blocchi con una prova che conservi il primo errore. Il controllo della
guardia precede il caricamento del byte anche quando il ramo è prevedibile.

## Quanto costa leggere una costante intera?

Abbiamo confrontato il lettore a coppie e [la scansione in TALE](../compilatore/scorri.tale)
sullo stesso Apple M4 con macOS 27.3.1, Python 3.9.6 e Z3 5.5.0. Il carico
è descritto [qui sotto](#quanto-costa-leggere-due-cifre-insieme). Con due
costanti il sorgente occupa 272 byte, con 256 ne occupa 12 993. Su venti
campioni per versione riportiamo mediana e 95º percentile in millisecondi.
Abbiamo alternato l’ordine delle compilazioni e confrontato sia gli alberi
con il lettore iniziale sia gli eseguibili firmati delle due versioni.
Ogni eseguibile ha restituito l’estremo previsto con ingresso 1.

| Costanti | Fase | A coppie, mediana / p95 | Intera, mediana / p95 | Variazione della mediana |
| ---: | --- | ---: | ---: | ---: |
| 2 | Lettura a nucleo pronto | 0,312 / 0,578 | 0,163 / 0,207 | −47,7% |
| 2 | Modifica fino alla firma | 234,957 / 248,167 | 240,305 / 316,039 | +2,3% |
| 256 | Lettura a nucleo pronto | 24,229 / 31,699 | 5,858 / 7,015 | −75,8% |
| 256 | Modifica fino alla firma | 256,057 / 284,651 | 243,816 / 253,687 | −4,8% |

Con 256 costanti e lo zero della guardia le richieste passano da 2561 a 257.
Il nucleo scorre i byte su CPU scalare. Il passo dipende dal prefisso precedente
e dal segno. Il guadagno deriva dalla riduzione degli scambi fra processi.
Con due costanti le richieste passano da 21 a 3. Il risparmio mediano di
0,149 ms in lettura viene assorbito dal resto della compilazione, che a ogni
invocazione verifica, genera e firma anche il nucleo. Il tempo completo sul
carico piccolo è aumentato e il p95 resta sopra l’obiettivo di 100 ms.

## Quanto costa leggere due cifre insieme?

Su Apple M4 con macOS 27.3.1, Python 3.9.6 e Z3 5.5.0 abbiamo confrontato
il passo a una cifra con [il passo a due cifre](../compilatore/accoppia.tale).
Ogni riga riporta la mediana e il 95º percentile in millisecondi su 20
esecuzioni per versione. La lettura comprende la costruzione dell’albero con
il nucleo già avviato. La compilazione comprende la scrittura del sorgente,
un nuovo processo `talec`, le prove, il riscontro, la firma e la pubblicazione.

| Costanti di 19 cifre | Fase | Una cifra, mediana / p95 | Due cifre, mediana / p95 | Riduzione della mediana |
| ---: | --- | ---: | ---: | ---: |
| 2 | Lettura | 0,402 / 0,671 | 0,274 / 0,320 | 31,7% |
| 2 | Compilazione | 245,229 / 265,245 | 242,173 / 265,884 | 1,2% |
| 256 | Lettura | 44,906 / 47,639 | 27,425 / 30,492 | 38,9% |
| 256 | Compilazione | 287,014 / 337,441 | 267,971 / 307,854 | 6,6% |

Per ripetere il carico, dichiara coppie di costanti `estremo0`, `estremo1` e
così via. Alla coppia di indice `i` a partire da zero assegna −2⁶³ + i e
2⁶³ − 1 − i. La funzione restituisce `estremo0` se `x >= 0` e `estremo1`
altrimenti e garantisce che il risultato sia uno dei due. Alterna la guardia
con `x < 0`. Dopo un giro di riscaldamento alterna anche l’ordine delle
versioni. Per ogni modifica abbiamo confrontato gli eseguibili firmati
byte per byte ed eseguito entrambi con ingresso 1.

Con 256 costanti le richieste scendono da 4865 a 2561, compreso lo zero
della guardia. Il prefisso successivo dipende dal risultato precedente.
Il calcolo scalare ARM64 riduce gli scambi fra processi e conserva i controlli
di superamento. Con due costanti la differenza sul tempo completo rientra
nella variabilità osservata.

## Scelta delle unità su Apple Silicon

**Requisito fondamentale.** Per ogni calcolo scegli la variante più veloce
fra quelle equivalenti sul Mac di destinazione, entro i vincoli di memoria e
di energia del carico. Conserva una variante scalare di riferimento.
Registra modello, versione di macOS, dimensioni, distribuzione degli ingressi,
costi di preparazione, tempo totale e incertezza della misura. Ogni nuova
ottimizzazione deve superare il confronto sui risultati e sugli errori.
Una pretesa di ottimalità richiede un insieme finito di alternative dichiarate
e una funzione di costo esplicita.

| Calcolo | Decisione da verificare |
| --- | --- |
| Singola scelta fra interi già disponibili | Usa la CPU e preferisci `CMP` con `CSEL` o `CSET`. Conserva il salto se anticipare un ramo può cambiare un errore o un effetto. |
| Sequenze contigue e indipendenti | Confronta il ciclo scalare con i vettori NEON. Dimostra limiti, assenza di sovrapposizioni dannose e correttezza degli ultimi elementi. |
| Blocchi indipendenti | Ripartisci il lavoro fra i nuclei mediante [Dispatch](https://developer.apple.com/documentation/dispatch/dispatchqueue/concurrentperform(iterations:execute:)). Considera creazione dei lavori, sincronizzazione, ordine degli errori e ripetibilità delle riduzioni. |
| Molti elementi con la stessa operazione | Valuta la GPU con [Metal](https://developer.apple.com/documentation/metal/calculating-threadgroup-and-grid-sizes). Misura preparazione, accessi, invio, sincronizzazione e recupero dei dati. Verifica ampiezza degli interi e valori di confine. |
| Operazioni su tensori compatibili con Core ML | Valuta il Neural Engine con [le unità ammesse](https://developer.apple.com/documentation/coreml/mlcomputeunits) e consulta il [piano di calcolo](https://developer.apple.com/documentation/coreml/mlcomputeplan). Core ML decide la collocazione. Verifica la precisione richiesta e registra l’esecuzione osservata. |

### Dal dispositivo disponibile alla scelta per funzione

`make unita` chiede a macOS quali dispositivi espone tramite
[Swift](../strumenti/unita.swift). Per leggere la scelta del generatore
esegui `./talec esempi/area.tale --piano`. Per ogni funzione il piano indica
la CPU scalare e conta nel codice i salti condizionali, le chiamate, le
selezioni e gli accessi alla pila. Un salto presente in un ramo mai percorso
conta comunque una volta. Per sapere quante volte viene eseguito e quanto
costa occorre misurare il programma con ingressi dichiarati.

Il piano descrive il calcolo di **una posizione**. La [regola `per ogni`](lingua.md#un-calcolo-per-ogni-elemento)
permette di applicarlo a ingressi indipendenti. Anche per una sequenza il
conteggio delle istruzioni del corpo resta scalare. Usa `--compila --lotto -` per
[confrontare le unità sui dati](#un-lotto-quattro-percorsi-di-calcolo).
Con `make -j4 esempi compilatore` si parallelizzano invece fino a quattro
compilazioni distinte.

Il compilatore usa anche il parallelismo fra prove indipendenti di uno
stesso sorgente. `--piano` riporta ogni gruppo e il limite dei processi Z3
simultanei. Nel [nucleo di avvio](autocompilazione.md) si verificano prima
`scorri` e `seleziona` insieme, poi `avvio`. Con il precedente passo
a una cifra, sul Mac M4 con dieci nuclei
logici, otto coppie di esecuzioni in ordine alternato hanno dato mediane di
150,5 ms con un solo processo alla volta e 116,6 ms con i due risolutori
indipendenti. La misura inizia a sorgenti letti e finisce alla consegna delle
formule da `dimostra`. Gli obblighi prodotti coincidevano byte per byte.
L’avvio completo comprende anche la generazione del nucleo e la firma.

Il [piano](../tale/unita.py) elenca le letture e le scritture esplicite
del corpo, compresi gli indicatori e la pila. Ogni istruzione deve avere
un modello. Il generatore blocca la pubblicazione se un’istruzione sfugge
al modello o se il corpo scrive un registro protetto. L’elenco riguarda
le istruzioni locali. Il piano della funzione chiamata descrive il suo
calcolo e [la convenzione interna](catena.md#come-si-chiama-una-funzione-privata)
copre ingresso e ritorno. Il riscontro calcola la pila massima dalla
precondizione pubblica, inclusi i salvataggi delle funzioni private raggiunte.
I 32 byte del lettore d’ingresso sono separati.

In [area](../esempi/area.tale) il prodotto usa direttamente due volte
`x19`, lascia la metà alta in `x2` e la bassa in `x0`. La verifica del segno
rimane attiva. Il corpo di `quadrato` scende da otto a quattro istruzioni e
da due a zero accessi alla pila. Le chiamate con due parametri già nei
registri richiedono due copie e un salto con collegamento. Il caso generale
conserva il primo argomento sulla pila mentre calcola il secondo.

Nella [ricorsione in coda](catena.md#come-si-riparte-senza-aggiungere-una-cornice)
ogni ripresa usa un salto diretto e una o due copie dei parametri. Il piano
conta i punti di ripresa nel codice. In [trasferisci](../esempi/trasferisci.tale)
la pila del calcolo raggiunge 32 byte indipendentemente dal numero di passi.
Con `--compila --lotto -` basta una funzione ricorsiva anche privata per usare il solo
percorso scalare ARM64. Le selezioni vettoriali valutano entrambi i rami
e continuerebbero a calcolare il passo ricorsivo anche nel caso base.

In [turni](../esempi/turni.tale) i tre richiami si eseguono in ordine sulla
CPU ARM64. Il padre copia prima due parole, poi l’indice e il dato della
variante e infine altre due parole. Per ogni parola la copia usa una lettura
e una scrittura a spostamento costante. Il codice evita un ciclo sui campi
e un salto per parola. Il [riscontro](../tale/riscontro_sospese.py) ricava
gli spostamenti dalle firme. La fase successiva dipende da quella corrente
e il numero di visite varia con i dati. Il calcolo del lotto resta sulla CPU
scalare. La pila occupa spazio proporzionale alla profondità, mentre il numero
di visite può crescere molto più rapidamente.

In [somma](../esempi/somma.tale) il sorgente contiene un’addizione dopo
la chiamata ricorsiva. La [trasformazione con accumulatore](catena.md#dove-si-conserva-il-calcolo-ancora-da-completare)
usa `x21` per la somma parziale. Con `./talec esempi/somma.tale --piano`
si contano una ripresa, zero chiamate con collegamento e un massimo di
32 byte di pila per il calcolo. Il modello include i temporanei liberati
prima del salto. Gli accessi contati nel corpo sono statici e il costo
di esecuzione varia con il numero di passi.

### Un lotto, quattro percorsi di calcolo

Prendi [campioni](../esempi/campioni.tale). Per ogni segnale e fondo fra
−500 e 500, il risultato è il maggiore fra zero e `2 * segnale - fondo + 3`.
Con le coppie `(0, 4)`, `(1, 5)` e `(500, -500)` si ottengono, in ordine,
`0`, `0` e `1503`. I tre casi coprono il ramo negativo, la soglia e il
massimo ammesso. Dalla radice del progetto, su macOS arm64, prova
la [sequenza](../esempi/sequenza.tale) e la sua variante scalare.

```sh
printf '0 4\n1 5\n500 -500\n' | ./talec esempi/sequenza.tale --compila --lotto -
printf '0 4\n1 5\n500 -500\n' | ./talec esempi/campioni.tale --compila --lotto -
```

Entrambe le invocazioni emettono un valore per riga. L’uscita di errore
riporta le misure e i motivi di esclusione. Prova anche
`printf '1 5\n501 0\n' | ./talec esempi/campioni.tale --compila --lotto -`.
La seconda coppia viola il requisito. Il [comando](../tale/comando.py)
trattiene tutti i risultati e termina con codice 1.

Il [confronto](../tale/lotto.py) usa come riferimento l’intera risposta
nativa. Un lotto vuoto evita l’avvio delle unità di calcolo. Una sola riga
passa per la CPU una volta. Con almeno due righe la CPU controlla prima
il dominio di tutte le coppie. Solo dopo si preparano gli altri candidati.

| Percorso | Preparazione e limiti |
| --- | --- |
| [CPU arm64](../tale/lotto_nativo.py) | Un processo riusa il calcolo scalare. Verifica la precondizione di ogni coppia e scrive i risultati a blocchi di 1024 elementi al massimo. |
| [CPU NEON](../tale/neon.py) | Due corsie da 64 bit per istruzione. Il [generatore vettoriale](../strumenti/neon.c) tratta anche la coda dispari. Z3 controlla i lemmi sul prodotto e sulla selezione. |
| [Metal](../tale/grafica.py) | Il generatore traduce il corpo e le funzioni private. Il [programma Swift](../strumenti/grafica.swift) compila una volta il nucleo e assegna una posizione della griglia a ogni coppia. Il chiamante deve avere già controllato il dominio. |
| [Core ML](../tale/rete.py) | Il traduttore riconosce `max(0, a*x + b*y + c)` in una funzione isolata o applicata direttamente a una sequenza. Il [programma Swift](../strumenti/neurale.swift) accetta il modello solo se il piano preferisce il Neural Engine per lo strato affine. |

Per Core ML, i coefficienti e gli ingressi devono avere modulo al massimo
2048. Inoltre `|a*x| + |b*y| + |c| ≤ 2048` per ogni coppia. Il vincolo
mantiene rappresentabili esattamente in FP16 anche prodotti e somme parziali.
Nel caso di `campioni` la somma arriva a 1503. Il piano descrive una preferenza
del sistema. Per attribuire un tempo al dispositivo occorre osservare dove
è stata eseguita la previsione.

Su macOS arm64 con Z3 e `swiftc` esegui le prove dalla radice. Il controllo
neurale del piano richiede macOS 14.4 o successivo. I programmi Swift usano
i moduli di sistema. `swiftc -O` li compila in una cartella temporanea a ogni
invocazione. Il modello Core ML nasce dai coefficienti della funzione e
lavora a blocchi di 65 536 posizioni, completando l’ultimo con zeri. Leggi anche i motivi
delle eventuali prove saltate.

```sh
python3 -B -m unittest -v prove.test_canale prove.test_lotto_nativo
python3 -B -m unittest -v prove.test_grafica prove.test_rete prove.test_neurale
```

### Riutilizzare la scelta fra lotti

Per misurare più file della stessa lunghezza, usa `--compila` e ripeti `--lotto`. Il primo lotto
serve per confrontare i candidati. Per i successivi TALE tiene aperti i canali
e ripete il controllo scalare sui nuovi valori. Una scelta precedente per
Core ML richiede un nuovo controllo di esattezza. Un disaccordo esclude il
candidato e il comando prosegue con il riferimento scalare.

```sh
mkdir -p build
printf '0 0\n5 1\n-1 0\n' > build/secondo.txt
printf '3 7\n0 4\n500 -500\n' | ./talec esempi/sequenza.tale --compila --lotto - --lotto build/secondo.txt
```

Si leggono `2`, `0`, `1503` e poi `3`, `12`, `1`, un risultato per riga.
Se togli l’ultima riga da `secondo.txt`, TALE indica il secondo file,
le tre righe attese e le due lette. Si ferma prima di aprire il file
successivo e lascia vuota l’uscita ordinaria.

Il comando accetta al massimo 64 lotti, una sola occorrenza di `-` e
1 048 576 righe complessive. Se il primo lotto contiene una sola coppia,
il comando usa il percorso scalare per tutta la serie.

### Due risultati per vettore

Su macOS arm64, [TALE](../tale/neon.py) traduce l’albero tipato in funzioni
C con intrinseche NEON. Il generatore assegna nomi propri a registri logici
e funzioni. `/usr/bin/clang` compila il sorgente in una cartella temporanea
e `codesign` verifica la firma prima dell’avvio. Se manca lo strumento
o un controllo fallisce, il confronto prosegue senza questo candidato.

Una coppia di righe contiene `x₀ y₀ x₁ y₁`. Il caricamento intercalato
forma i vettori `(x₀, x₁)` e `(y₀, y₁)`. Un confronto con segno produce
una maschera per corsia. Così la prima riga può scegliere il ramo vero
e la seconda il falso. Le operazioni aritmetiche usano parole senza segno
modulo 2⁶⁴ anche nei rami scartati. TALE richiede la rappresentabilità dei
passi sul percorso effettivamente scelto.

Il prodotto usa due metà per operando. Ponendo B = 2³², il prodotto di
`a + bB` e `c + dB` vale `ac + (ad + bc)B` modulo 2⁶⁴. Z3 controlla
l’identità con il riporto e la selezione con maschera. Le [prove mirate](../prove/test_neon.py)
alterano le formule, verificano il rifiuto di un esito inconcluso e confrontano
le risposte native. Questi controlli assumono la corretta traduzione degli
intrinseci da parte di Clang. Il confronto con la CPU copre i dati del lotto.

```sh
python3 -B -m unittest -v prove.test_neon
```

### Come leggere i tempi del lotto

La prima esecuzione di ciascun acceleratore comprende la preparazione, la
compilazione con Clang per NEON o con Swift per Metal e Core ML e il primo scambio. Ogni risposta deve coincidere byte per
byte con quella nativa. Il confronto a regime comprende cinque giri con
ordine di partenza alternato. Ogni durata include l’invio dei dati, il
calcolo e la ricezione su un [canale già aperto](catena.md#come-si-trasmette-un-lotto).
Il cronometro si ferma prima del confronto dei byte. Il comando riporta
anche il minimo e il massimo. Una differenza in una sola posizione o un errore
di trasporto esclude l’acceleratore. Un errore della CPU scalare ferma il confronto.
La mediana più bassa decide la scelta. A parità prevale il primo candidato
nell’ordine CPU scalare, NEON, Metal, Core ML. Il comando esegue un ultimo controllo sul
vincitore. Se un acceleratore fallisce in questo passaggio usa la risposta
originale della CPU.

La [prova Metal](../prove/test_grafica.py) invia un nucleo scritto a mano.
Il comando `--compila --lotto -` confronta invece il nucleo generato con la CPU sui dati
forniti. La [prova neurale](../prove/test_neurale.py) esercita due lotti
successivi di 65 539 e 7 coppie. Il secondo permette di individuare risultati
residui nel blocco parzialmente riempito. La coincidenza su questi dati
vale per le richieste osservate. Una dimostrazione per ogni ingresso ammesso
richiederebbe un modello anche delle traduzioni e delle librerie usate.

Per stimare quando convenga cambiare unità misura sullo stesso Mac lotti di
1, 1024, 1025, 65 536 e 65 539 coppie. Registra separatamente la durata totale
del comando, che comprende anche l’avvio e le dimostrazioni. Per ripetere
molte volte un unico calcolo conta soprattutto il tempo a regime. Per una
sola richiesta è decisivo il costo complessivo.

### Riscontro su una sequenza dispari

Ripeti una singola coppia per isolare il costo di trasporto e del calcolo.
Per controllare anche la posizione finale usa il caso da 65 539 righe.

```sh
python3 -c 'print("3 7\n" * 65539, end="")' | ./talec esempi/sequenza.tale --compila --lotto - | sort | uniq -c
```

L’unica riga finale deve indicare 65 539 occorrenze di `2`. Una sessione
locale su Apple Silicon ha dato le seguenti mediane in microsecondi per lotto.
Ciascuna riga riporta cinque invii dopo la preparazione.

| Righe | ARM64 scalare | NEON | Metal | Core ML |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 24,0 | 20,2 | 360,1 | 304,0 |
| 65 536 | 988,2 | 206,6 | 833,8 | 1 103,4 |
| 65 539 | 915,7 | 192,0 | 1 103,8 | 1 336,0 |

Per tre righe lo scarto fra i due percorsi sulla CPU è di pochi microsecondi.
La prima preparazione di NEON ha richiesto circa 158 ms in un’altra invocazione
su tre coppie diverse. Chi esegue un lotto una volta sola deve contare anche
questa spesa e la valutazione degli altri candidati.

### Quando il calcolo ripaga il trasferimento

Su un Mac Apple M4 abbiamo eseguito il comando una volta per ciascun carico.
La tabella riporta la mediana dei cinque invii a processi già avviati,
in microsecondi per l’intero lotto. In grassetto compare la scelta del comando.

| Calcolo | Elementi | CPU arm64 | CPU NEON | GPU Metal | Core ML con preferenza Neural Engine |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Sequenza](../esempi/sequenza.tale) | 3 | 23,5 | **23,2** | 367,7 | 320,6 |
| Sequenza | 65 536 | 778,4 | **237,4** | 845,0 | 1052,1 |
| [Traiettoria](../esempi/traiettoria.tale) | 131 072 | 9648,7 | 3720,5 | **1454,0** | Escluso |

Per ripetere il confronto dalla radice, cambia il numero di righe della
prima prova da 3 a 65 536. L’ordine delle scelte può cambiare a ogni lancio.
Per tre elementi l'intervallo osservato della CPU era 20,8–53,5 µs e quello
di NEON 19,0–41,9 µs. Una differenza di 0,3 µs fra le mediane richiede
ulteriori ripetizioni per stabilire se sia stabile.

```sh
python3 -c 'for i in range(3): print(i % 1001 - 500, (113 * i) % 1001 - 500)' |
    ./talec esempi/sequenza.tale --compila --lotto - > /dev/null
python3 -c 'for i in range(131072): print(i % 1001)' |
    ./talec esempi/traiettoria.tale --compila --lotto - > /dev/null
```

Nell’ultimo caso ciascuno dei 32 passi conserva l’intervallo da 0 a 1000.
Metal ha impiegato circa 1,45 ms a regime. La preparazione con il primo
invio ha richiesto 590,7 ms. Questo costo supera il risparmio di un solo
invio. Le misure riguardano il Mac e i carichi dichiarati.

In una seconda esecuzione abbiamo riusato il processo vincitore per due file
di 131 072 righe. Il primo contiene `i % 1001`, il secondo `(9 * i + 12) % 1001`
per indici da zero. La mediana a regime del primo lotto era 9,89 ms per
ARM64, 3,70 ms per NEON e 1,35 ms per Metal. Il comando ha scelto la GPU
anche per il secondo invio. Tutti i 262 144 risultati coincidevano sia con
la CPU sia con l’applicazione diretta della regola 32 volte in Python.

### Stato della macchina e criterio di ammissione

Il modello deve associare a ogni istruzione letture, scritture, larghezze,
valori ancora necessari, effetti sulla memoria e possibili uscite. Per ogni
variante ricava il massimo numero di valori contemporaneamente vivi, i
trasferimenti sulla pila, le dipendenze fra istruzioni e i salti. Scarta
un’assegnazione che distrugge un valore vivo. Conta il costo di salvare e
ripristinare i registri attraverso le chiamate. Rispetta le [convenzioni Apple
arm64](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms)
e la [convenzione AAPCS64](https://github.com/ARM-software/abi-aa/blob/main/aapcs64/aapcs64.rst).

- Considera `x0…x30` con gli alias `w` che azzerano la metà alta alla scrittura.
  Tieni conto degli usi temporanei di `x16` e `x17`, escludi `x18`, proteggi
  `x29` e `x30`. Interpreta il codice 31 secondo l’istruzione come zero o pila.
- Traccia `PC`, allineamento di `SP`, indicatori `NZCV`, registri vettoriali
  `v0…v31` e relative viste, stato e controllo in virgola mobile. Ogni estensione
  deve dichiarare i registri aggiuntivi prima di poterli usare.
- Dimostra l’equivalenza con Z3 dove esiste una semantica formalizzata.
  Un controesempio, un errore o un esito inconcluso fermano la produzione
  del codice ottimizzato. Confronta le durate sul dispositivo.

La prima applicazione copre le **coppie dirette** nella precondizione e
nel corpo. Il [riscontro](../tale/riscontro.py) vincola i registri e gli
effetti ammessi. Il [modello a 64 bit](../tale/macchina.py) ricava dai byte
gli operandi e la condizione, ricostruisce gli indicatori della sottrazione
e cerca una discordanza con il confronto con segno. Per `massimo` restano
vivi i due ingressi in `x19` e `x21` fino a `CSEL`. Tra le due parole sono
vivi anche gli indicatori necessari alla scelta. Il risultato va in `x0`.
Il corpo richiede due istruzioni, zero salti e zero accessi alla pila.

Per le chiamate private il lettore riscontra parola per parola le istruzioni
di ingresso e di ritorno. Un teorema generale controllato con Z3 descrive il
salvataggio e il ripristino di `x29`, `x30`, `x19` e `x21`. Con una pila
inizialmente allineata a 16 byte, le due coppie occupano 32 byte e conservano
l’allineamento. Il corpo deve restituire la pila alla base della sua cornice
e preservare i dati salvati. L’allocazione generale dei registri rimane da sviluppare.

```sh
./talec esempi/massimo.tale --piano
./talec esempi/massimo.tale --piano | z3 -in -smt2
./talec esempi/area.tale --piano | z3 -in -smt2
```

Per ogni domanda il risultato atteso è `unsat`. Esclude una discordanza
nel modello considerato. Le [prove della macchina](../prove/test_macchina.py)
invertono una condizione per esigere un controesempio.

## Obiettivi e metodo di confronto

Sono requisiti di progetto. Ogni confronto deve conservare il significato,
l’architettura, gli ingressi, la versione degli strumenti e le proprietà richieste.

| Situazione | Soglia da raggiungere | Come stabilirlo |
| --- | --- | --- |
| Modifica locale con processo già pronto | Meno di **100 ms** al 95º percentile fino al nuovo eseguibile verificato e firmato | Modificare davvero il calcolo di una funzione, con dipendenze disponibili. Cronometrare anche la sostituzione del file. |
| Compilazione completa di sviluppo | **Dieci volte più rapida di Rust** in modalità di sviluppo sui carichi concordati | Media geometrica dei rapporti fra tempi Rust e TALE su programmi equivalenti, senza prodotti precedenti e con generazione di codice e firma comparabili. Pubblicare i singoli rapporti. |
| Esecuzione nativa ottimizzata | Competere con il codice prodotto da LLVM al livello `-O3` su arm64 | Obiettivo iniziale per l’insieme dei carichi: durata media geometrica al massimo 1,10 volte quella del riferimento. Pubblicare anche i casi peggiori e lo spazio occupato. |
| Controllo di una grande libreria di prove | Riesaminare solo le dichiarazioni interessate con lavoro parallelo ripetibile | Per una modifica privata con interfaccia invariata, zero nuove verifiche dei soli chiamanti opachi. Confrontare anche il controllo completo da zero. |

Il confronto con Rust misura l’esperienza di sviluppo. Va dichiarato
esattamente quali proprietà dimostra ciascuna catena. Il confronto con LLVM
riguarda le prestazioni degli eseguibili. I due confronti richiedono programmi
di dimensioni e struttura paragonabili. Sono traguardi ancora da misurare.

## Prima misura e confronto dopo la modifica alla firma

Abbiamo alternato due calcoli equivalenti del [quadrato](../esempi/quadrato.tale).
Ogni esecuzione avvia un nuovo processo con lo stesso percorso sorgente.
La seconda espressione aggiunge zero, quindi cambia realmente il calcolo da
verificare. Sono comprese apertura del processo, lettura, prove e chiusura.
Il tempo parte subito dopo la scrittura del sorgente. Per la produzione nativa
comprende anche emissione, riscontro, firma, controllo della firma e pubblicazione.

Su un Mac Apple M4 arm64, macOS 27.3.1, Python 3.9.6 e Z3 5.5.0, in una
sessione di lavoro locale, abbiamo ottenuto questi valori.

| Operazione | Mediana | 95º percentile | Minimo e massimo |
| --- | ---: | ---: | ---: |
| `--verifica` | 121,3 ms | 128,1 ms | 119,2–132,4 ms |
| Eseguibile firmato | 140,3 ms | 146,8 ms | 137,1–175,5 ms |

Il sorgente di riferimento dichiara `pubblica funzione quadrato(lato: Intero) restituisce Intero`.
Il confronto usa lo stesso contratto con due calcoli equivalenti. L’esperimento
è stato ripetuto dopo l’introduzione delle firme con parametri tipati.

Sono misure storiche su un singolo file e un solo Mac. Per confrontarle con
il compilatore attuale ripeti entrambe le serie. Solo la serie con `--compila`
include il nucleo di avvio.
Ogni invocazione riparte dal sorgente. La differenza fra mediane comprende più operazioni e rumore di sistema.
Per attribuire il costo alla firma occorre cronometrare direttamente la firma.
Per il profilo incrementale usa la [misura a sessione aperta](#quando-si-scende-sotto-100-ms-dalla-modifica-alla-firma).

Dalla radice del progetto si può ripetere l’esperimento. La cartella è
temporanea e il sorgente originale rimane disponibile per il confronto.

```sh
python3 -B - <<'PY'
from pathlib import Path
from statistics import median
from subprocess import check_output, run, DEVNULL
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from hashlib import sha256
import platform

for comando in (["sw_vers", "-productVersion"], ["sysctl", "-n", "machdep.cpu.brand_string"],
                ["python3", "--version"], ["z3", "--version"]):
    print(check_output(comando, text=True).strip())
print(platform.machine())
fonte = Path("esempi/quadrato.tale").read_bytes()
print("Impronta del sorgente", sha256(fonte).hexdigest())
corpo = "    lato * lato"
testo = fonte.decode("utf-8")
assert testo.count(corpo) == 1
with TemporaryDirectory() as cartella:
    file = Path(cartella) / "quadrato.tale"
    for modo in ("verifica", "compilazione"):
        comando = ["./talec", file]
        comando.append("--verifica" if modo == "verifica" else "--compila")
        tempi = []
        for i in range(35):
            variante = corpo + " + 0" if i % 2 else corpo
            file.write_text(testo.replace(corpo, variante), encoding="utf-8")
            prima = perf_counter_ns()
            run(comando, check=True, stdout=DEVNULL)
            tempi.append((perf_counter_ns() - prima) / 1_000_000)
        misure = sorted(tempi[5:])
        print(modo, "in millisecondi, mediana, p95, minimo, massimo")
        print(median(misure), misure[28], misure[0], misure[-1])
PY
```

Per ciascuna serie si scartano cinque avviamenti e si ordinano trenta durate.
Il 95º percentile è la ventinovesima durata. Una prova fallita interrompe
la serie. Un rifiuto rapido si misura a parte. Prima di dichiarare raggiunta
una soglia ripetere in tre sessioni a macchina scarica, specificando alimentazione,
versioni, impronta delle fonti e carico concorrente. Per la soglia dei 100 ms
usare il peggiore dei tre percentili. Registrare anche la durata con strumenti
già avviati e senza risultati riutilizzabili, per distinguere i due benefici.

## Come accorciare il ciclo

Il [verificatore](../tale/dimostra.py) riusa un processo Z3 per ciascun
nucleo di avvio e per la compilazione nativa di una funzione isolata senza
scansione, catena o ricorsione sospesa. Prima di ogni domanda invia `reset`.
Con più funzioni distribuisce le domande indipendenti fra processi separati.
In [modalità continua](verifica.md#quando-due-controlli-possono-condividere-una-risposta)
una risposta già controllata può evitare un nuovo avvio di Z3.

Per valutare una sessione con `push` e `pop`, confrontala a parità di sorgente
con i contesti azzerati. Prepara un caso con un lemma vero seguito da uno
falso e due funzioni con parametri omonimi. Se una premessa resta visibile
nella domanda successiva, scartare l’ottimizzazione.

Per estendere il riuso dalle singole risposte alle dipendenze fra funzioni
il progetto prevede questa suddivisione del lavoro.

1. Associare ogni modifica a una versione immutabile del testo. Il lettore
   conserva le posizioni per le diagnosi e produce una forma tipata stabile.
   Un commento aggiorna righe e impronta del sorgente, anche se la formula è identica.
2. Registrare quali definizioni ha letto ogni domanda. Una funzione visibile
   solo tramite il contratto dipende dalla promessa dimostrata. Se la prova
   espande il corpo, dipende anche dal corpo. Ogni risultato riporta le ipotesi
   usate, comprese quelle ereditate.
3. Separare le chiavi. Per la logica servono enunciato, regole, tipi, ipotesi,
   dipendenze, versione e opzioni degli strumenti. Per il codice servono anche
   rappresentazione, architettura, convenzioni di chiamata e ottimizzazioni.
   Il controllo di una firma riguarda proprio il file consegnato.
4. Appena il risultato pubblico di una dichiarazione resta uguale dopo il
   ricalcolo, ferma la propagazione alle dipendenze che vedono solo quel risultato.
   Avvia in parallelo i controlli indipendenti. Mantieni l’ordine dei lemmi che
   si citano e presenta gli errori secondo la posizione nel sorgente.
5. Se arriva un testo più recente, annulla le richieste superate. Controlla la
   versione immediatamente prima di pubblicare il file. Un prodotto di un’altra
   revisione non può soddisfare la richiesta corrente.
6. Conserva localmente solo esiti controllabili e completi. Rifiuta dati
   corrotti, ipotesi cambiate e versioni sconosciute. Una risposta inconclusa
   resta inconclusa. Per un risultato esterno ricontrolla la prova in isolamento.

**Primo esperimento.** Due funzioni, una chiamata e la stessa promessa.
Cambia soltanto un commento, poi il calcolo del chiamato e infine il suo
contratto. Registra quante dichiarazioni si ricontrollano. Ripeti senza
riuso. Gli esiti devono coincidere in tutti e tre i casi. Una correzione che
sposta una riga deve spostare anche la diagnosi. Prima di memorizzare prove
su disco è sufficiente un confronto fra due letture in memoria.

## Come misurare i programmi nativi

Comincia con calcoli in serie, lettura di interi e copia di intervalli quando
la lingua li renderà esprimibili. Poi passa a una decodifica, un calcolo
numerico vettoriale e alla costruzione dello stesso compilatore. Verifica
prima l’uguaglianza dei risultati per il carico scelto. Misura tempo di avvio,
elaborazione a regime, occupazione massima e dimensione del codice.

Confronta programmi che leggono gli stessi dati, con identica gestione degli
errori. Fai consumare il risultato a un osservatore esterno. Per attribuire
il tempo al calcolo riduci il peso dell’avvio eseguendo molte operazioni per
processo. Mantieni anche il dato complessivo percepito dall’utente. Una misura
che include una prova omessa, un errore ignorato o un risultato diverso
non è confrontabile.

## Risultati da cui partire

- [Compilazione incrementale di Rust](https://rustc-dev-guide.rust-lang.org/queries/incremental-compilation-in-detail.html). Se un risultato ricalcolato resta uguale, alcune dipendenze possono rimanere valide. È il motivo per distinguere interfaccia e corpo.
- [Architettura di rust-analyzer](https://github.com/rust-lang/rust-analyzer/blob/master/docs/book/src/contributing/architecture.md). Separare la posizione del testo dal significato aiuta a riusare i risultati dopo un cambiamento editoriale.
- [Valutazione incrementale in Bazel](https://bazel.build/reference/skyframe). Registrare anche le letture indirette è necessario per conoscere tutte le dipendenze.
- [Controllo dei costi di verifica in Dafny](https://dafny.org/v4.8.1/VerificationOptimization/VerificationOptimization). Isolare gli obblighi permette di individuare una proprietà costosa e di provare formulazioni equivalenti.
- [Misure del compilatore Rust](https://github.com/rust-lang/rustc-perf) e [raccolta di prove LLVM](https://llvm.org/docs/TestSuiteGuide.html). Riprendiamo la distinzione tra tipo di modifica, costo di compilazione ed esecuzione dei programmi prodotti.
