<!--
SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
SPDX-License-Identifier: BSD-3-Clause
-->

# Scala di autosufficienza e stadi del compilatore

Questa pagina orienta la pianificazione tecnica. È informativa: non modifica
la sintassi, la semantica o lo stato di alcuna PNT. Gli stati normativi restano
quelli dell'[indice ufficiale](../normativa/INDICE.md); le capacità candidate
attuate sotto PNT in Bozza non estendono il canone Accettato.

La definizione del traguardo, le condizioni obbligatorie e i programmi
dimostrativi sono nella
[strategia di autocompilazione](STRATEGIA-DI-AUTOCOMPILAZIONE.md); questa pagina
resta la vista compatta dello stato osservato.

## Criterio di avanzamento

Il prossimo incremento non è il più piccolo scarto numerico dimostrabile, ma la
più piccola estensione semantica che renda esprimibile una nuova classe di
programmi e avanzi la costruzione del compilatore.

Prima di aprire una nuova fase non banale, la sua scheda deve rispondere:

1. Quale nuova classe di programmi diventa esprimibile?
2. Quale nuova proprietà del compilatore viene realizzata?
3. Quanto avvicina alla possibilità di scrivere `talec` in TALE?

Se la terza risposta è trascurabile, la fase non è normalmente prioritaria.
Un limite interno più ampio appartiene a implementazione e prove, salvo che
attraversi una codifica, un contratto di risorse o un confine osservabile.

## Dorsale semantica

La scala non promette sintassi futura e non sostituisce il processo PNT.
Ordina le capacità necessarie al TALE nucleare e all'autocompilazione.

| Gradino | Stato osservato | Criterio per superarlo |
| --- | --- | --- |
| Espressioni | Attuato nel profilo Accettato F2–F3km | Espressioni tipate compilate fino a Mach-O |
| Nucleo e dialetti | Architettura PNT-0359 e calcolo PNT-0361 proposti; dialetti distinti dai profili di garanzia | Attraversare il processo e ampliare il calcolo senza confonderlo con Seed o RI |
| Procedure | Attuato nel profilo Accettato `talec-funzioni*`, PNT-0318 Accettata | Parametri, chiamate e ritorni fino a Mach-O |
| Variabili locali | Attuato nel profilo Accettato `talec-funzioni*`, PNT-0319 Accettata | Legami locali tipati e frame verificabile |
| Ambiti | Attuato nel profilo Accettato `talec-funzioni*`, PNT-0321 Accettata | Ambiti lessicali di ramo fino a Mach-O |
| Condizioni | Selezione pura PNT-0320 e controllo PNT-0321 Accettate | Valutazione del solo ramo scelto e flusso verificabile |
| Ricorsione funzionale | PNT-0360…0411 e PNT-0443…0479 candidate: `funzione`, TALE-0 centrale e RI a blocchi; Seed produce direttamente in T0Z1 cinquantasette prodotti fino a una politica finale che riceve tre `RisultatoIntero` distinti e ordinati, mentre PNT-0476…0479 rendono raggiungibili dal comando le politiche PNT-0407…0410 fino a due verificatori binari atteso/osservato, risultati composti e ripiego scalare; valida e abbassa `RIG1`, collega il TALO ed esegue Fibonacci 55, fattoriale 120 e i dimostratori 42/30/24/37 nel Mach-O nativo | Prossimo nodo semantico: ridurre un riconoscitore chiuso (PNT-0411 è già raggiunta dal comando tramite la parte anteriore componibile PNT-0443, con uscite 42/30/24/37 verificate dalla prova pubblica); provenienza autenticata ed eliminazione delle rappresentazioni temporanee storiche restano rafforzamenti separati |
| Cicli | Attuato nel profilo Accettato `talec-funzioni*`, PNT-0322 Accettata | Iterazione limitata e riduzione immutabile fino a Mach-O |
| Strutture dati | Coppia/vettore/passaggio Accettati PNT-0323…0325 (`T0D1`/`T0A1`/`T0P1`); possesso da quattro membri Accettato PNT-0326 (`T0M1`) | Estendere i prestiti PNT-0327/0328 oltre il profilo call-scoped senza alias impliciti |
| Sequenze e testo | Valore immutabile di 1…3 byte, vista call-scoped su 1…4 byte e file RIM1 esterno verso la parte posteriore, PNT-0351…0358 Accettate | Collegare capacità dinamica all'ingresso del linguaggio |
| Riferimenti e memoria | Possesso PNT-0326, prestiti PNT-0327/0328 e vista puntatore-lunghezza PNT-0354 Accettati e attuati nel prodotto Seed | Estendere la composizione senza alias impliciti né fuga |
| Moduli | PNT-0329…0347 Accettate e attuate; PNT-0427 conserva la regressione RIG1 e PNT-0428…0442 portano TALI/TALO autonomi e TALP v2 `N=2…4` nell'invocazione pubblica, delimitando e pianificando con PNT-0346 e collegando con l'emettitore generale PNT-0347 | Conservare il confine modulare mentre la parte anteriore produce strutture sostanziali invece di riconoscere soli insiemi chiusi |
| Compilazione separata | Nucleo moduli PNT-0329…0349 Accettato e attuato fino a cinque TALO; RIM1 PNT-0350…0358 separa inoltre la parte posteriore | Collezione dinamica o più definizioni/sezioni dati |
| Rappresentazione intermedia | RIM1 canonica per dieci discriminanti `0…9`, passata come file esterno fra due stadi Seed da 50.559 e 30.495 byte con diagnostica TRD1, PNT-0350…0358 Accettate; PNT-0412…0479 Bozze aggiungono il comando unico e la catena modulare separata; PNT-0443…0475 sviluppano T0Z1/RIG1 fino alla politica finale su tre risultati e PNT-0476…0479 riusano i confini PNT-0407…0410 da 242/394, 261/402, 394/643 e 436/659 byte nel comando | Ridurre i riconoscitori chiusi senza reinterpretare TALI, TALO, TALP o RIM1 (PNT-0411 è già raggiunta dal comando tramite PNT-0443) |
| Libreria fondamentale | Non attuato | Primitive necessarie a software ordinario e al compilatore |
| `talec` scritto in TALE | Non attuato | Il compilatore è esprimibile e costruibile con la catena TALE |
| Autocompilazione riproducibile | Non attuato | Generazioni successive di `talec` coincidono secondo il contratto adottato |

## Stadi del compilatore

Ogni confine deve tendere ad avere ingresso e uscita osservabili,
deterministici e verificabili. «Parziale» indica che la funzione esiste ma il
confine è ancora incorporato in uno stadio più grande o non possiede una forma
serializzata autonoma.

| Stadio | Stato osservato | Prossimo rafforzamento |
| --- | --- | --- |
| Testo sorgente | Osservabile | Conservare lessico e diagnostiche deterministici |
| Analisi lessicale | Parziale, incorporata nel frontend | Esporre token e posizioni con un contratto verificabile |
| Analisi sintattica | Parziale, incorporata nel frontend | Separare il riconoscimento dalla semantica |
| Albero sintattico | Non autonomo | Definire una forma osservabile senza confonderla con TALE-0 |
| Risoluzione dei nomi | Osservabile fino al profilo canonico `T0B1`, inclusi locali posseduti e due prestiti espliciti | Estendere la gerarchia oltre blocchi e cicli terminali |
| Controllo dei tipi | Parziale nei profili correnti | Produrre esito tipato indipendente dall'abbassamento |
| TALE-0 | Varianti storiche fino a `T0W1`; 73 `T0Z1` di base PNT-0365/0367/0372…0426 prodotte in Seed, inclusi fattoriale ricorsivo, prodotti migrati, descrittore vettore compatto, parametro vettore, proprietario, uno o due prestiti call-scoped e cinquantasette percorsi diretti dal sorgente; PNT-0443…0475 sviluppano la classe composta fino alla politica ternaria strutturata da 1.136 byte e PNT-0476…0479 espongono nel comando le T0Z1 PNT-0407…0410 da 242, 261, 394 e 436 byte; T0K1, T0M1, T0R1 e T0B1 restano oracoli storici nei casi migrati | Eliminare le rappresentazioni temporanee storiche interne (PNT-0411 è già raggiunta dal comando tramite PNT-0443) |
| Rappresentazione intermedia | RIM1 Accettata nel prodotto per profili `0…9`; RIM1 estesa candidata `10…14` in prodotti separati; Seed produce e abbassa RIG1 PNT-0366…0427/0443…0479, inclusa la politica PNT-0475 da 1.297 byte e le politiche PNT-0407…0410 da 394/402/643/659 byte ora raggiungibili pubblicamente; il TALO più recente della classe componibile misura 2.023 byte. Il limite dei valori virtuali resta 16 e quello delle celle interne indirizzabili resta 32; PNT-0428…0442 conservano TALI/TALO, fanno convergere PNT-0342 su TALP v2 e applicano PNT-0346/PNT-0347 a `N=2…4` | Estendere la propagazione strutturata senza sostituire RIM1 o monoliticizzare la compilazione separata |
| Selezione delle istruzioni | Osservabile e byte-identica dall'ingresso RIG1 nel prodotto Seed e nell'oracolo | Ampliarla soltanto su richiesta semantica |
| AArch64 | Osservabile nel profilo | Estendere catalogo e validazione con le capacità semantiche |
| TALO | Osservabile e validato | Supportare le nuove forme senza perdere determinismo |
| Collegamento | Osservabile nel profilo minimo | Evolvere verso più unità e simboli |
| Mach-O | Osservabile ed eseguibile | Conservare riproducibilità pre-firma ed esecuzione verificata |

## Prossimo varco

Il varco di **calcolo funzionale ricorsivo disciplinato** è ora dimostrato
nell'oracolo candidato PNT-0360. Compone controllo condizionale non stretto,
sottrazione controllata e ricorsione mutua su un argomento intero staticamente
decrescente. `fibonacci(10) = 55` attraversa TALE-0 testuale, AArch64, TALO,
Mach-O ed esecuzione nativa senza precalcolo ospitante. La selezione pura a
valutazione completa di PNT-0320 resta inadatta al caso base perché valuta
entrambi i rami.

Il confine è ora nel prodotto fino al Mach-O: PNT-0365 propone `T0Z1` e il
trasformatore scritto in Seed produce forme centrali per sette procedure, le
sette varianti `funzione`, quattro alternative storiche, un'alternativa
funzionale su parametro, una sottrazione letterale, tre forme di ricorsione
diretta disciplinata, una riduzione ramificata, un corpo con due destinazioni,
una coppia e una componente di tre funzioni mutuamente ricorsive, incluse catene di somme e il fattoriale moltiplicativo,
senza sorgente incorporato.
La macchina Seed produce il vettore funzionale di riferimento da 108 byte in modo byte-identico;
PNT-0366/0368 lo abbassano nella `RIG1` da 527 byte, la validano e generano lo stesso TALO
AArch64 da 871 byte dell'oracolo. Il collegatore Seed separato produce il Mach-O
pre-firma da 20.480 byte e l'esecuzione termina con 55. PNT-0367 aggiunge la
RIG1 del fattoriale da 253 byte e il TALO da 495 byte con `MUL`; il Mach-O
termina con 120. PNT-0368 rende canonica l'unione esplicita: il dimostratore
da 245 byte produce un TALO da 478 byte e termina con 42. PNT-0369 aggiunge un
prodotto binario locale direttamente alla RI: il vettore da 95 byte produce un
TALO da 316 byte e termina con 42 sulla macchina Seed. PNT-0370 aggiunge la
somma binaria e l'analisi totale: entrambe le varianti attraversano la RIG1 da
305 byte, il TALO da 572 byte e terminano complessivamente con 42. Le diagnostiche `TRG1`
distinguono forma, semantica e risorse RIG1 dal TALO
illecito. PNT-0371 porta `elemento(coppia(20, 42), 1, 0)` nel confine TALE-0
centrale e lo specializza nella RIG1 da 80 byte e nel TALO da 292 byte; la
parte posteriore Seed produce il Mach-O con uscita 42. PNT-0372 chiude il tratto
anteriore: la macchina Seed produce T0D1 da 119 byte, T0Z1 da 76 byte e la
stessa RIG1, conservando la categoria di procedura. PNT-0373 risolve poi un
vettore binario locale T0A1 da 159 byte, elimina il legame immutabile monouso
e lo normalizza nella stessa T0Z1/RIG1 fino al Mach-O con uscita 42. PNT-0374
conserva un legame composto T0Z1 quando entrambe le componenti sono proiettate:
T0A1 da 196 byte diventa T0Z1 da 130 byte e RIG1 da 95 byte con una costruzione
e due proiezioni, fino al Mach-O con uscita 42. PNT-0375 produce direttamente
la stessa T0Z1 dal sorgente e usa un seedbc transitorio da 36.232 byte dopo la
validazione condivisa PNT-0390, lasciando T0A1 al solo percorso di
confronto. PNT-0376 produce direttamente anche il prodotto nominato, con un
artefatto transitorio da 36.124 byte contro 64.310 del percorso migrato.
PNT-0377 elimina T0D1 dal percorso candidato della coppia incorporata: 33.775
byte contro 64.194. PNT-0378 conserva `40 più 2` e `10 per 2` come componenti
del prodotto: T0Z1 e RIG1 misurano 108 byte, il TALO 340 byte e il frontend
Seed separato 43.128 byte. PNT-0379 inizializza `base` una volta e ne riusa lo
stesso valore virtuale in entrambe le componenti: T0Z1 124 byte, RIG1 102 byte,
TALO 332 byte e frontend Seed 46.456 byte. PNT-0380 valuta `base`, poi `scarto`
dipendente, e riusa entrambi: T0Z1 156 byte, RIG1 110 byte, TALO 348 byte e
frontend Seed 46.624 byte. PNT-0381 combina un parametro con un legame locale
attraverso una chiamata: T0Z1 169 byte, RIG1 151 byte, TALO 420 byte e frontend
Seed 63.986 byte dopo la validazione condivisa PNT-0390. PNT-0382 distingue due
parametri e due argomenti: T0Z1 191 byte, RIG1 159 byte, TALO 436 byte e
frontend Seed 64.137 byte. PNT-0383 compone poi il risultato della chiamata
binaria in una seconda chiamata unaria: T0Z1 257 byte, RIG1 231 byte, TALO 559
byte e frontend Seed 64.540 byte. PNT-0384 conserva il risultato composto in un legame locale e lo usa due
volte senza ricalcolo: T0Z1 289 byte, RIG1 239 byte, TALO 575 byte e frontend
Seed 64.744 byte. PNT-0385 conserva due risultati unari come argomenti ordinati
di una chiamata binaria: T0Z1 269 byte, RIG1 240 byte, TALO 567 byte e
frontend Seed 64.588 byte. PNT-0386 nomina gli stessi risultati in legami
distinti: T0Z1 301 byte, RIG1 240 byte, TALO 567 byte e frontend Seed 64.836
byte. PNT-0387 usa due procedure produttrici diverse: T0Z1 354 byte, RIG1 302
byte, TALO 681 byte e frontend Seed dedicato 55.167 byte; tutti i Mach-O
terminano con 42. PNT-0388 riusa il risultato della prima procedura presso la
seconda e presso la chiamata finale: T0Z1 352 byte, RIG1 294 byte, TALO 671
byte e frontend Seed dedicato 56.272 byte; il Mach-O termina con 42. PNT-0389
inoltra lo stesso risultato a `aumenta` e `raddoppia` e ricompone i loro esiti:
T0Z1 433 byte, RIG1 365 byte, TALO 793 byte e frontend Seed dedicato 57.725
byte; il Mach-O termina con 42. PNT-0390 rende i due consumatori mutuamente
esclusivi e riunisce il solo risultato selezionato: T0K1 620 byte, T0Z1 337
byte, RIG1 438 byte e TALO 816 byte attraversano stadi Seed separati da
42.744/13.092/14.546/25.407/8.080 byte; il Mach-O termina con 42 e la variante
vera con 24. PNT-0391 elimina il confine T0K1 dal percorso candidato: un solo
seedbc da 52.936 byte riceve il sorgente e produce la stessa T0Z1 da 337 byte;
RIG1, TALO e Mach-O restano invariati e T0K1 viene costruito soltanto come
oracolo storico. PNT-0392 aggiunge quindi un risultato d'errore
interprocedurale chiuso: T0Z1/RIG1/TALO da 116/216/506 byte attraversano stadi
Seed da 20.667/2.354/31.967/6.840 byte; il Mach-O produce 42 sul ramo errore e
24 sul ramo successo, senza reinterpretare RIM1.
PNT-0393 conserva lo stesso esito in `esito: RisultatoIntero`: la T0Z1 cresce
a 132 byte per rendere osservabili legame e riferimento, mentre RIG1/TALO
restano 216/506 byte e byte-identiche a PNT-0392. Gli stadi Seed misurano
21.359/2.829/31.967/6.840 byte; la chiamata inizializzatrice compare una sola
volta e le uscite restano 42/24.

PNT-0394 inoltra `esito` a `gestisce(esito: RisultatoIntero)`: la T0Z1 da 179
byte conserva firma e riferimenti, la RIG1 da 272 byte usa
`(Somma[Intero,Intero]) → Intero` e il TALO da 619 byte ricostruisce il
parametro dai registri `X0`/`X1`. Gli stadi Seed misurano
22.535/3.972/32.198/7.292 byte e le uscite restano 42/24.

PNT-0395 aggiunge `ripiego: Intero` dopo il parametro risultato: T0Z1/RIG1/TALO
misurano 198/280/635 byte e la firma RI diventa
`(Somma[Intero,Intero], Intero) → Intero`. L'ABI usa `X0`/`X1`/`X2`; gli stadi
Seed misurano 22.882/4.170/32.230/7.356 byte e discriminano le uscite 42, 24 e
37.

PNT-0396 sostituisce il solo ripiego trasportato con `base: Intero` e
`incremento: Intero`, entrambi usati in `base più incremento`. T0Z1/RIG1/TALO
misurano 233/302/675 byte; la firma RI diventa
`(Somma[Intero,Intero], Intero, Intero) → Intero` e l'ABI usa
`X0`/`X1`/`X2`/`X3`. Gli stadi Seed misurano
23.484/4.596/32.318/7.516 byte e discriminano le uscite 42, 24 e 37.

PNT-0397 nomina la somma in `ripiego: Intero`. T0Z1 misura 249 byte e conserva
tipo, indice e riferimento locale; RIG1/TALO restano 302/675 byte perché il
legame puro e monouso è eliminato nel solo ramo d'errore. Gli stadi Seed
misurano 23.869/4.754/32.318/7.516 byte e discriminano ancora 42, 24 e 37.

PNT-0398 introduce `parziale` e l'alias tipato `ripiego`. T0Z1 misura 265 byte
e conserva i due indici e la dipendenza; RIG1/TALO restano 302/675 byte perché
l'alias puro è eliminato. Gli stadi Seed misurano
24.280/4.924/32.318/7.516 byte e discriminano ancora 42, 24 e 37.

PNT-0399 sostituisce l'alias con `ripiego = parziale più incremento`. T0Z1
misura 281 byte e conserva due somme dipendenti; RIG1/TALO crescono a 310/691
byte. Il criterio di risorsa distingue le diciotto posizioni riservate dalle
dodici celle effettivamente indirizzate. Gli stadi Seed misurano
25.676/5.060/32.350/7.580 byte e discriminano ancora 42, 24 e 37.

PNT-0400 aggiunge `avanzato = parziale più incremento` e calcola
`ripiego = parziale più avanzato`. T0Z1/RIG1/TALO misurano 313/318/707 byte;
il valore virtuale del primo calcolo alimenta due somme distinte. Il fotogramma
riserva venti posizioni e ne indirizza tredici. Gli stadi Seed misurano
24.989/5.348/32.382/7.644 byte e discriminano ancora 42, 24 e 37.

PNT-0401 sostituisce il terzo calcolo lineare con un'alternativa: `parziale`
viene definito nel blocco d'errore e letto in entrambi i successori dominati.
T0Z1/RIG1/TALO misurano 334/385/771 byte; il fotogramma riserva ventiquattro
posizioni e ne indirizza quindici. Gli stadi Seed misurano
25.247/5.806/32.650/7.900 byte e discriminano ancora 42, 24 e 37.

PNT-0402 nomina il valore dei rami in `scelto` e calcola
`ripiego = scelto più incremento` nella continuazione comune. T0Z1/RIG1/TALO
misurano 366/416/779 byte; il fotogramma riserva ventisei posizioni e ne
indirizza sedici. Gli stadi Seed misurano 27.635/6.168/32.774/7.932 byte e
discriminano 42, 24 e 40.

PNT-0403 inoltra direttamente `parziale` dal ramo falso, riusa il parametro di
`unione` in `ripiego = scelto più incremento` e quindi in
`totale = scelto più ripiego`. T0Z1/RIG1/TALO misurano 382/416/779 byte; il
fotogramma resta di ventisei posizioni con sedici celle indirizzate. Gli stadi
Seed misurano 27.759/6.328/32.774/7.932 byte e discriminano 42, 24 e 70.

PNT-0404 fa convergere due componenti ordinate nella stessa `unione`: il ramo
vero invia base e incremento, il ramo falso invia la loro somma e base. Il
successore riceve due parametri `Intero` distinti e li usa in due somme
dipendenti. T0Z1/RIG1/TALO misurano 403/417/779 byte; il fotogramma resta di
ventisei posizioni con sedici celle indirizzate. Gli stadi Seed misurano
26.167/6.388/32.778/7.932 byte e discriminano 42, 24 e 30.

PNT-0405 fa convergere un intero `RisultatoIntero` nella stessa `unione`: il
ramo vero costruisce un successo, quello falso chiama un produttore e ciascun
arco trasferisce insieme variante e contenuto. Il successore riceve un
parametro `Somma[Intero,Intero]` e lo analizza. T0Z1/RIG1/TALO misurano
160/325/610 byte; il fotogramma di `principale` riserva diciotto posizioni e
ne indirizza sedici. Gli stadi Seed misurano 22.216/4.077/34.215/7.256 byte e
discriminano 42, 24 e 30.

PNT-0406 conserva due `RisultatoIntero` locali distinti: `iniziale()` e
`alternativo()` vengono valutate in ordine, i risultati occupano `%0` e `%1`
e due `salta_somma` applicano la priorità primo successo, secondo successo,
ripiego. T0Z1/RIG1/TALO misurano 176/330/585 byte; il fotogramma di
`principale` riserva quattordici posizioni e gli stadi Seed misurano
22.059/3.378/35.665/7.156 byte. Le uscite native discriminanti sono 42, 30 e
24.

PNT-0407 inoltra gli stessi due valori a `gestisce(primo, secondo)`. Il
consumatore espone due parametri `Somma[Intero,Intero]`, li carica negli indici
zero e uno e applica due `salta_somma` ordinati. T0Z1/RIG1/TALO misurano
242/394/730 byte; gli stadi Seed misurano 23.359/4.232/37.637/7.736 byte e
le coppie ABI `X0`/`X1` e `X2`/`X3` restano distinte. Le uscite native sono
42, 30 e 24.

PNT-0408 estende la chiamata a `gestisce(primo, secondo, ripiego)`. Il terzo
parametro è un `Intero` scelto dal chiamante, caricato nell'indice due del
consumatore e usato soltanto se entrambi i risultati sono errori.
T0Z1/RIG1/TALO misurano 261/402/746 byte; gli stadi Seed misurano
23.720/4.472/39.421/7.800 byte. Le coppie restano in `X0`…`X3`, il ripiego
occupa `X4` e le uscite native discriminanti sono 42, 30, 24 e 37.

PNT-0409 rende `verificaSintassi` e `verificaTipi` due produttrici unarie. Il
codice zero seleziona un successo distinto; gli altri codici diventano il
contenuto dell'errore. Ogni somma attraversa un'unione interna, il ritorno e la
chiamata prima di raggiungere il consumatore ternario. T0Z1/RIG1/TALO
misurano 394/643/1.003 byte, gli stadi Seed 24.890/5.940/42.655/8.828 byte e
le uscite native restano 42, 30, 24 e 37.

PNT-0410 separa il riferimento dalla misura. Entrambe le produttrici ricevono
`atteso` e `osservato`, confrontano i due parametri e conservano il secondo nel
ramo d'errore. T0Z1/RIG1/TALO misurano 436/659/1.035 byte, gli stadi Seed
25.694/6.412/45.103/8.956 byte e le uscite native restano 42, 30, 24 e 37.

PNT-0411 produce le due misure in `osservaSintassi()` e `osservaTipi()` prima
delle verifiche. Ogni osservatore contiene due costanti, una somma e un
ritorno; `principale` conserva destinazioni distinte e inoltra i risultati al
consumatore ternario. T0Z1/RIG1/TALO misurano 538/793/1.255 byte, gli stadi
Seed 27.268/7.632/48.277/9.836 byte e le uscite native restano 42, 30, 24 e
37. La variante parametrica è rinviata perché richiede un contratto di frame
esplicito, non un aumento implicito del limite.

| Quesito | Risposta del varco PNT-0393 |
| --- | --- |
| Nuova classe di programmi | Stadi che nominano un successo o errore tipato prima di gestirlo |
| Nuova proprietà del compilatore | Tipo e ambito del risultato locale attraversano T0Z1 e si risolvono nello stesso valore virtuale, senza duplicare la chiamata |
| Avanzamento verso `talec` in TALE | Analisi e diagnostiche possono essere mantenute come valori locali espliciti prima della totalizzazione |

| Quesito | Risposta del varco PNT-0394 |
| --- | --- |
| Nuova classe di programmi | Funzioni riutilizzabili che ricevono e gestiscono un esito tipato prodotto altrove |
| Nuova proprietà del compilatore | Firme, chiamate e parametri composti attraversano T0Z1, RIG1 e ABI senza perdita di tipo |
| Avanzamento verso `talec` in TALE | Produzione delle diagnostiche e politica di recupero possono vivere in fasi distinte |

| Quesito | Risposta del varco PNT-0395 |
| --- | --- |
| Nuova classe di programmi | Funzioni che ricevono un esito tipato e una politica scalare di recupero scelta dal chiamante |
| Nuova proprietà del compilatore | Firme logiche miste sono validate e tradotte in tre registri macchina senza perdere ordine o tipo |
| Avanzamento verso `talec` in TALE | Uno stadio può inoltrare una diagnostica e parametrizzare il codice di recupero senza duplicare l'analisi |

| Quesito | Risposta del varco PNT-0396 |
| --- | --- |
| Nuova classe di programmi | Funzioni nelle quali la politica di recupero dipende da due valori forniti dal chiamante |
| Nuova proprietà del compilatore | Una firma logica mista occupa quattro registri e alimenta un calcolo reale nel solo ramo d'errore |
| Avanzamento verso `talec` in TALE | Uno stadio può derivare un codice diagnostico da contesto e incremento senza collassare il risultato tipato |

| Quesito | Risposta del varco PNT-0397 |
| --- | --- |
| Nuova classe di programmi | Funzioni che nominano una politica di recupero calcolata prima di eliminare un risultato tipato |
| Nuova proprietà del compilatore | Un legame scalare puro attraversa T0Z1 con ambito esplicito ed è eliminato senza duplicazione nella RIG1 |
| Avanzamento verso `talec` in TALE | Le fasi possono usare nomi intermedi leggibili senza imporre una materializzazione residua nel codice generato |

| Quesito | Risposta del varco PNT-0398 |
| --- | --- |
| Nuova classe di programmi | Funzioni che inoltrano una politica di recupero attraverso due nomi locali dipendenti |
| Nuova proprietà del compilatore | Due ambiti scalari annidati attraversano T0Z1; un alias puro è eliminato senza cambiare la cardinalità del calcolo |
| Avanzamento verso `talec` in TALE | Le fasi possono trasferire risultati intermedi fra legami successivi, preservando tipo e provenienza lessicale |

| Quesito | Risposta del varco PNT-0399 |
| --- | --- |
| Nuova classe di programmi | Funzioni che derivano il ripiego con due trasformazioni scalari ordinate e dipendenti |
| Nuova proprietà del compilatore | Il primo valore locale alimenta una seconda somma osservabile fino al codice macchina; le risorse sono validate sugli accessi reali |
| Avanzamento verso `talec` in TALE | Le fasi possono comporre più passi elementari senza collassare nomi, tipi o ordine di valutazione |

| Quesito | Risposta del varco PNT-0400 |
| --- | --- |
| Nuova classe di programmi | Trasformazioni che riusano un risultato intermedio in due calcoli successivi |
| Nuova proprietà del compilatore | Un valore locale conserva identità e dominanza attraverso due consumatori distinti fino al codice macchina |
| Avanzamento verso `talec` in TALE | Le fasi possono diramare e ricomporre dati intermedi necessari ad analisi e diagnostiche |

| Quesito | Risposta del varco PNT-0401 |
| --- | --- |
| Nuova classe di programmi | Calcoli che preparano una volta un valore e lo riusano in rami condizionali esclusivi |
| Nuova proprietà del compilatore | Il validatore ricava la dominanza dal grafo e distingue definizioni di dominatori da definizioni di fratelli o successori |
| Avanzamento verso `talec` in TALE | Analisi e diagnostiche possono condividere stato preparato prima di una decisione senza duplicarlo nei rami |

| Quesito | Risposta del varco PNT-0402 |
| --- | --- |
| Nuova classe di programmi | Calcoli che scelgono un valore in rami esclusivi e continuano con una trasformazione comune |
| Nuova proprietà del compilatore | Due argomenti d'arco distinti confluiscono in un parametro di blocco tipato, unico valore visibile alla continuazione |
| Avanzamento verso `talec` in TALE | Analisi alternative possono convergere in uno stato uniforme senza duplicare lo stadio successivo |

| Quesito | Risposta del varco PNT-0403 |
| --- | --- |
| Nuova classe di programmi | Continuazioni che riusano il valore scelto in più trasformazioni dipendenti |
| Nuova proprietà del compilatore | Un parametro di blocco tipato conserva identità e dominanza attraverso due consumatori nel successore comune |
| Avanzamento verso `talec` in TALE | Lo stato ricomposto da analisi alternative può alimentare più passi comuni senza duplicare i rami |

| Quesito | Risposta del varco PNT-0404 |
| --- | --- |
| Nuova classe di programmi | Continuazioni comuni che ricompongono più valori correlati scelti da rami esclusivi |
| Nuova proprietà del compilatore | Arità, ordine, tipo e provenienza di due argomenti d'arco sopravvivono alla stessa unione |
| Avanzamento verso `talec` in TALE | Stato e metadati prodotti da analisi alternative possono convergere insieme senza duplicare la continuazione |

| Quesito | Risposta del varco PNT-0405 |
| --- | --- |
| Nuova classe di programmi | Alternative che producono un risultato tipato completo e lo totalizzano in una continuazione comune |
| Nuova proprietà del compilatore | Un parametro di blocco composto conserva insieme discriminante, contenuto, tipo e provenienza attraverso l'unione |
| Avanzamento verso `talec` in TALE | Diagnostiche o esiti prodotti da analisi alternative possono convergere prima di una fase comune di recupero |

| Quesito | Risposta del varco PNT-0406 |
| --- | --- |
| Nuova classe di programmi | Funzioni che conservano due esiti composti locali e ne applicano una priorità esplicita |
| Nuova proprietà del compilatore | Due destinazioni `Somma[Intero,Intero]` restano distinte fra legami e analisi successive senza alias |
| Avanzamento verso `talec` in TALE | Una fase può mantenere separati gli esiti di due sottoprocedure prima di selezionare il primo valore utile |

| Quesito | Risposta del varco PNT-0407 |
| --- | --- |
| Nuova classe di programmi | Fasi che consegnano insieme due esiti composti a un consumatore responsabile della scelta |
| Nuova proprietà del compilatore | Due coppie `Somma[Intero,Intero]` attraversano la stessa chiamata con arità, ordine e componenti distinti |
| Avanzamento verso `talec` in TALE | Una fase successiva può ricevere più esiti di sottoprocedure senza anticiparne la politica di recupero |

| Quesito | Risposta del varco PNT-0408 |
| --- | --- |
| Nuova classe di programmi | Fasi che consegnano due esiti composti e una politica scalare di recupero allo stesso consumatore |
| Nuova proprietà del compilatore | Una firma ternaria mista conserva due coppie composte e un quinto argomento ABI scalare, con arità, ordine e tipi distinti |
| Avanzamento verso `talec` in TALE | Il chiamante può scegliere la politica di recupero mentre una fase successiva conserva la responsabilità di totalizzare più esiti |

| Quesito | Risposta del varco PNT-0409 |
| --- | --- |
| Nuova classe di programmi | Verifiche unarie distinte il cui successo o errore dipende dal codice ricevuto |
| Nuova proprietà del compilatore | Una somma tipata attraversa alternativa, unione interna, ritorno, due chiamate e il consumatore ternario senza superare il frame corrente |
| Avanzamento verso `talec` in TALE | Analisi sintattica e tipizzazione possono essere modellate come funzioni separate con recupero centralizzato |

| Quesito | Risposta del varco PNT-0410 |
| --- | --- |
| Nuova classe di programmi | Verifiche binarie di fase che confrontano un valore atteso con uno osservato e conservano la misura discordante |
| Nuova proprietà del compilatore | Due parametri distinti attraversano confronto e ramo; il valore osservato diventa contenuto dell'errore senza copie sintetiche |
| Avanzamento verso `talec` in TALE | Il calcolo delle osservazioni di fase può restare separato dalla loro validazione e dal recupero nel chiamante |

| Quesito | Risposta del varco PNT-0411 |
| --- | --- |
| Nuova classe di programmi | Risultati di funzioni scalari di fase alimentano verifiche binarie che restituiscono risultati composti |
| Nuova proprietà del compilatore | Chiamate annidate nulle, ordine di valutazione, destinazioni virtuali e ritorni ABI diventano osservabili insieme |
| Avanzamento verso `talec` in TALE | Produzione dell'osservazione, validazione e recupero possono vivere in procedure distinte |

Il varco di **prodotto binario nella RI generale** è attuato come candidato
PNT-0369. La coppia di interi è immutabile, locale al blocco e priva di identità:
costruzione e proiezioni statiche sono tipizzate e serializzate in RIG1, mentre
il backend usa due celle interne soltanto nelle procedure interessate. TALE-0,
firme e ABI restano invariati.

| Quesito | Risposta del varco del prodotto |
| --- | --- |
| Nuova classe di programmi | Trasformazioni RI che conservano e separano due risultati correlati |
| Nuova proprietà del compilatore | Valore composto non scalare validato, serializzato e disposto nel frame |
| Avanzamento verso `talec` in TALE | Parser e verificatori possono rappresentare risultati strutturati prima delle varianti d'errore |

Il varco di **somma binaria nella RI generale** è attuato come candidato
PNT-0370. Le iniezioni sinistra e destra conservano un contenuto intero; il
terminale di analisi deve nominare due blocchi distinti e trasferisce il
contenuto al parametro del solo ramo scelto.

| Quesito | Risposta del varco della somma |
| --- | --- |
| Nuova classe di programmi | Trasformazioni RI con due esiti distinti e contenuto tipato |
| Nuova proprietà del compilatore | Analisi esaustiva verificata e selezione del ramo dal discriminante |
| Avanzamento verso `talec` in TALE | Risultati di parser e verificatori possono distinguere successo ed errore senza sentinelle |

Il varco di **prodotto nei confini centrali** è attuato come candidato
PNT-0371. Riusa la coppia letterale di PNT-0323, conserva prodotto e accesso
totalizzato nella TALE-0 semantica e abbassa soltanto indici statici zero/uno
nelle operazioni RIG1 già validate.

| Quesito | Risposta del varco della parte anteriore |
| --- | --- |
| Nuova classe di programmi | Funzioni pure che costruiscono una coppia letterale e ne selezionano una componente statica |
| Nuova proprietà del compilatore | Tipo e struttura composti attraversano sorgente, TALE-0 e RI senza una seconda grafia |
| Avanzamento verso `talec` in TALE | Alberi e risultati strutturati iniziano a condividere la dorsale semantica centrale |

Il varco di **migrazione composta nella catena Seed** è attuato come candidato
PNT-0372. Il prodotto non è incorporato nella RI: nasce dal sorgente, attraversa
la forma storica T0D1, viene conservato nella T0Z1 tipata e soltanto allora è
specializzato nella proiezione RIG1.

| Quesito | Risposta del varco Seed |
| --- | --- |
| Nuova classe di programmi | Procedure pure con coppia letterale e accesso statico compilate interamente dalla catena Seed |
| Nuova proprietà del compilatore | Migrazione semantica composta e categoria di procedura restano osservabili e verificabili |
| Avanzamento verso `talec` in TALE | La prima struttura dati centrale non dipende più da un abbassamento ospitante |

Il varco di **prodotto nominato nei confini centrali** è attuato come candidato
PNT-0373. Il vettore binario letterale di PNT-0324 acquisisce un nome locale;
la migrazione Seed ne verifica l'unico uso, risolve il riferimento e normalizza
il programma nelle forme prodotto già esistenti senza introdurre memoria.

| Quesito | Risposta del varco nominato |
| --- | --- |
| Nuova classe di programmi | Procedure che nominano un prodotto immutabile prima di proiettarne una componente |
| Nuova proprietà del compilatore | Un legame composto attraversa risoluzione e confine storico ed è eliminato con equivalenza verificata |
| Avanzamento verso `talec` in TALE | Tabelle e risultati strutturati possono iniziare a essere nominati localmente senza alias o allocazione |

Il varco di **riuso del prodotto locale** è attuato come candidato PNT-0374.
La TALE-0 conserva il legame risolto e il riferimento composto; la RIG1 emette
una sola costruzione e usa lo stesso valore virtuale per entrambe le proiezioni.

| Quesito | Risposta del varco di riuso |
| --- | --- |
| Nuova classe di programmi | Procedure che usano entrambe le componenti di un prodotto immutabile |
| Nuova proprietà del compilatore | Condivisione composta osservabile dal legame T0Z1 fino al valore virtuale RIG1 |
| Avanzamento verso `talec` in TALE | Tabelle e risultati strutturati alimentano più trasformazioni senza duplicare la costruzione |

Il varco di **produzione centrale diretta** è attuato come candidato PNT-0375:
scanner e parser Seed costruiscono T0Z1 senza materializzare T0A1; la migrazione
storica resta un oracolo byte-identico.

| Quesito | Risposta del varco diretto |
| --- | --- |
| Nuova classe di programmi | Nessuna; il profilo PNT-0374 conserva la stessa semantica |
| Nuova proprietà del compilatore | Produzione sorgente → TALE-0 centrale senza documento storico intermedio |
| Avanzamento verso `talec` in TALE | Primo tratto della parte anteriore allineato all'architettura finale, con metà circa dell'artefatto transitorio |

PNT-0376 generalizza il varco diretto al **prodotto nominato monouso**: i due
profili condividono scanner, parser e involucro T0Z1, mentre la migrazione T0A1
resta un oracolo separato.

PNT-0377 completa il varco diretto per i prodotti attuali con la **coppia
incorporata**: la testata di procedura e l'involucro T0Z1 sono condivisi, T0D1
resta soltanto nella radice storica verificabile.

PNT-0378 attua il varco delle **componenti calcolate** con un frontend separato
che condivide le primitive e conserva i calcoli fino alla RIG1.

| Quesito | Risposta del varco calcolato |
| --- | --- |
| Nuova classe di programmi | Prodotti binari formati da due espressioni aritmetiche pure su letterali |
| Nuova proprietà del compilatore | Gli alberi delle componenti restano espliciti fino alla RIG1 e sono valutati in ordine prima della costruzione |
| Avanzamento verso `talec` in TALE | Le strutture intermedie possono contenere risultati di trasformazioni, non soltanto costanti impacchettate |

PNT-0379 attua il varco del **legame intero nelle componenti**: la T0Z1
conserva il riferimento locale tipato e l'abbassamento lo elimina in favore di
un unico valore virtuale condiviso dai due alberi aritmetici.

| Quesito | Risposta del varco con legame |
| --- | --- |
| Nuova classe di programmi | Prodotti binari le cui componenti dipendono da un risultato intero nominato precedente |
| Nuova proprietà del compilatore | Risoluzione lessicale e condivisione di una sola inizializzazione scalare attraversano T0Z1 e RIG1 |
| Avanzamento verso `talec` in TALE | Tabelle e nodi strutturati possono dipendere da risultati intermedi senza precalcolo ospitante |

PNT-0380 attua il varco dei **due legami interi dipendenti**: la seconda
inizializzazione legge la prima, la T0Z1 conserva due ambiti annidati e la RIG1
riusa entrambi i valori virtuali nelle componenti.

| Quesito | Risposta del varco con due legami |
| --- | --- |
| Nuova classe di programmi | Prodotti alimentati da una breve catena di risultati intermedi nominati |
| Nuova proprietà del compilatore | Due ambiti lessicali ordinati attraversano T0Z1 e diventano valori RIG1 valutati una sola volta |
| Avanzamento verso `talec` in TALE | Dimensioni, scarti e risultati intermedi possono comporsi prima della costruzione di un nodo strutturato |

PNT-0381 attua il varco della **composizione tra parametro e legame locale**:
la procedura ausiliaria riceve un intero, inizializza una sola volta un valore
derivato e usa entrambi nel prodotto prima di restituirne una componente alla
procedura chiamante.

| Quesito | Risposta del varco parametrico |
| --- | --- |
| Nuova classe di programmi | Procedure che costruiscono un valore strutturato a partire da un ingresso e da un risultato intermedio nominato |
| Nuova proprietà del compilatore | Arità e chiamata attraversano T0Z1 mentre parametro e locale restano in ambienti distinti fino alla RIG1 |
| Avanzamento verso `talec` in TALE | Uno stadio può ricevere dati, derivare metadati e assemblare un nodo senza incorporare l'ingresso nel sorgente |

PNT-0382 attua il varco delle **due posizioni parametriche distinte**: la
procedura ausiliaria riceve due interi, deriva un legame da entrambi e conserva
ordine e identità degli argomenti fino all'ABI.

| Quesito | Risposta del varco binario |
| --- | --- |
| Nuova classe di programmi | Procedure binarie che costruiscono un valore strutturato da due ingressi distinti e un risultato intermedio nominato |
| Nuova proprietà del compilatore | Le due posizioni della firma e della chiamata attraversano T0Z1 e RIG1 senza alias con l'ambiente locale |
| Avanzamento verso `talec` in TALE | Uno stadio può ricevere separatamente valore e configurazione, combinarli e assemblare un nodo verificabile |

PNT-0383 attua il varco del **risultato calcolato come argomento**: il valore
restituito dalla procedura binaria diventa l'unico argomento di una seconda
procedura unaria, senza formato o istruzione nuovi.

| Quesito | Risposta del varco composto |
| --- | --- |
| Nuova classe di programmi | Procedure che trasformano in sequenza il risultato prodotto da un altro stadio di calcolo |
| Nuova proprietà del compilatore | Il risultato della chiamata interna resta un valore virtuale ordinario e alimenta la chiamata esterna in ordine verificabile |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono comporsi come trasformazioni successive senza fondere i corpi o ricalcolare risultati |

PNT-0384 attua il varco del **risultato composto nominato**: la composizione
inizializza un legame `Intero`, poi due riferimenti allo stesso indice
alimentano una somma senza duplicare le chiamate.

| Quesito | Risposta del varco nominato |
| --- | --- |
| Nuova classe di programmi | Procedure che conservano e riusano un risultato calcolato intermedio |
| Nuova proprietà del compilatore | Chiamate, legame scalare, ambiente locale e somma conservano ordine e identità attraverso T0Z1 e RIG1 |
| Avanzamento verso `talec` in TALE | Uno stadio del compilatore può nominare il proprio risultato e condividerlo fra più consumatori locali |

PNT-0385 attua il varco dei **due risultati calcolati come argomenti**: due
chiamate unarie indipendenti producono valori virtuali distinti, poi una
chiamata binaria li consuma nelle posizioni zero e uno in ordine sorgente.

| Quesito | Risposta del varco con due risultati |
| --- | --- |
| Nuova classe di programmi | Procedure che combinano due risultati prodotti da stadi di calcolo indipendenti |
| Nuova proprietà del compilatore | Due valori di chiamata restano distinti attraverso T0Z1, RIG1 e ABI e alimentano posizioni osservabili |
| Avanzamento verso `talec` in TALE | Uno stadio può ricevere separatamente due risultati elaborati, come nodo e contesto o valore e configurazione |

PNT-0386 attua il varco dei **due risultati calcolati in legami distinti**: le
due chiamate unarie inizializzano indici locali zero e uno; i riferimenti
alimentano poi la chiamata binaria nello stesso ordine e l'abbassamento produce
la medesima RIG1 di PNT-0385.

| Quesito | Risposta del varco con due legami calcolati |
| --- | --- |
| Nuova classe di programmi | Procedure che conservano separatamente due risultati intermedi prima di combinarli |
| Nuova proprietà del compilatore | Due legami di chiamata attraversano T0Z1 senza alias e diventano due valori virtuali distinti in RIG1 |
| Avanzamento verso `talec` in TALE | Uno stadio può preparare separatamente due risultati strutturali prima di consegnarli al consumatore successivo |

PNT-0387 attua il varco delle **due procedure produttrici distinte**:
`incrementa` e `raddoppia` possiedono record e corpi separati; le chiamate
inizializzatrici mantengono destinazioni diverse fino alla RIG1 e al Mach-O.

| Quesito | Risposta del varco con due produttori |
| --- | --- |
| Nuova classe di programmi | Procedure che combinano risultati provenienti da trasformazioni diverse |
| Nuova proprietà del compilatore | Record, corpi, destinazioni di chiamata, legami e valori virtuali dei due produttori restano distinti |
| Avanzamento verso `talec` in TALE | Uno stadio può combinare risultati di passaggi diversi, come analisi e risoluzione oppure nodo e contesto |

PNT-0388 attua il varco del **riuso interprocedurale di un risultato**: il
valore prodotto da `incrementa` alimenta sia `aumenta` sia `calcola`, senza
ricalcolo o sostituzione con il letterale equivalente.

| Quesito | Risposta del varco con risultato condiviso |
| --- | --- |
| Nuova classe di programmi | Procedure che distribuiscono un risultato intermedio a più passaggi successivi |
| Nuova proprietà del compilatore | Un solo valore prodotto conserva identità e dominanza mentre alimenta due chiamate interprocedurali |
| Avanzamento verso `talec` in TALE | Uno stadio può condividere nodo, contesto o esito validato fra una trasformazione e il consumatore successivo senza ricalcolo |

PNT-0389 attua il varco della **ricomposizione di due consumatori distinti**:
il risultato di `incrementa` alimenta sia `aumenta` sia `raddoppia`; i due
valori derivati restano distinti e ordinati presso `calcola`.

| Quesito | Risposta del varco a diamante |
| --- | --- |
| Nuova classe di programmi | Procedure pure con diramazione di un valore verso due trasformazioni e successiva ricomposizione |
| Nuova proprietà del compilatore | Un valore dominante alimenta due consumatori distinti i cui esiti restano separati e ordinati fino alla ricomposizione |
| Avanzamento verso `talec` in TALE | Uno stadio può consegnare lo stesso nodo risolto a due analisi e ricombinarne gli esiti senza duplicare il lavoro comune |

PNT-0390 attua il varco del **ventaglio condizionale di due consumatori**: il
parametro formale di `scegli` è letto in entrambi i blocchi esclusivi, ma una
sola fra `aumenta` e `raddoppia` viene eseguita; i risultati confluiscono in un
parametro di unione `Intero`.

| Quesito | Risposta del varco condizionale |
| --- | --- |
| Nuova classe di programmi | Procedure pure che instradano un valore prodotto verso una sola di due trasformazioni interprocedurali |
| Nuova proprietà del compilatore | Lo stesso indice formale è disponibile in due blocchi mutuamente esclusivi e i risultati distinti vengono riuniti con un tipo comune |
| Avanzamento verso `talec` in TALE | Uno stadio può scegliere una sola analisi per un nodo e continuare con un esito uniforme senza eseguire il percorso escluso |

PNT-0391 attua il **confine monostadio del ventaglio condizionale**: il
sorgente variabile entra in un solo frontend Seed e la prima uscita osservabile
è T0Z1. Il percorso T0K1 → T0Z1 resta eseguito soltanto come oracolo di
equivalenza e non appartiene alla catena candidata.

PNT-0392 attua il varco del **risultato d'errore interprocedurale**: `tenta`
costruisce una delle due varianti, `inoltra` la restituisce senza collassarla e
`principale` usa `recupera` per distinguere contenuto di successo e ripiego.
La RI usa `Somma[Intero,Intero]` e `salta_somma` verso due blocchi totali; la
parte posteriore conserva la coppia in `X0`/`X1` fra le chiamate.

PNT-0393 attua il **legame locale del risultato interprocedurale**:
`principale` conserva `inoltra()` in `esito: RisultatoIntero` e lo passa a
`recupera`. TALE-0 e T0Z1 mantengono tipo, indice e ambito; la RI associa il
nome allo stesso valore virtuale prodotto dalla chiamata, perciò RIG1, TALO e
Mach-O coincidono con il programma PNT-0392 equivalente.

PNT-0394 attua il **parametro risultato interprocedurale**: `gestisce` riceve
il valore somma come unico parametro e lo elimina con `recupera`. Il chiamante
dispone variante e contenuto in `X0`/`X1`; il chiamato salva entrambi, ricrea
un valore virtuale composto e lo analizza con `salta_somma` totale.

PNT-0395 attua il **ripiego scalare nel parametro risultato**: `gestisce`
riceve il valore somma come parametro zero e il ripiego `Intero` come parametro
uno. Il chiamante dispone i tre componenti macchina in `X0`/`X1`/`X2`; il
blocco d'errore ricarica il parametro scalare invece di materializzare una
costante interna.

PNT-0396 attua il **ripiego calcolato nel parametro risultato**: `gestisce`
riceve il valore somma, `base` e `incremento`. Il chiamante dispone i quattro
componenti macchina in `X0`/`X1`/`X2`/`X3`; il blocco d'errore ricarica i due
scalari e li somma prima della restituzione, mentre il ramo di successo li
ignora in modo esplicito.

PNT-0397 attua il **ripiego locale calcolato**: `gestisce` nomina la somma in
un legame immutabile; T0Z1 ne conserva ambito e riferimento, mentre RIG1 lo
elimina nel ramo d'errore e resta byte-identica a PNT-0396.

PNT-0398 attua i **due legami dipendenti nel ripiego**: `parziale` conserva la
somma e `ripiego` ne è l'alias tipato; T0Z1 conserva entrambi, mentre RIG1
elimina l'alias e resta byte-identica a PNT-0396/0397.

PNT-0399 attua i **due calcoli dipendenti nel ripiego**: il secondo legame
somma ancora `incremento` al valore di `parziale`; T0Z1 conserva entrambi gli
ambiti, RIG1 conserva entrambe le somme e la parte posteriore accetta il
fotogramma perché l'indice massimo effettivamente indirizzato è undici.

PNT-0400 attua il **riuso locale in due consumatori del ripiego**: `parziale`
alimenta sia il calcolo di `avanzato` sia quello di `ripiego`; T0Z1 conserva
tre ambiti, RIG1 conserva tre somme e il valore virtuale condiviso, mentre
l'indice massimo effettivamente indirizzato è dodici.

PNT-0401 attua il **riuso locale attraverso blocchi dominati**: il blocco
`errore` definisce `parziale`, confronta l'incremento e salta verso
`ripiego_vero` o `ripiego_falso`; entrambi leggono il valore dominante, mentre
gli usi fra i due fratelli sono rifiutati. L'indice massimo effettivamente
indirizzato è quattordici.

PNT-0402 attua l'**unione locale dopo rami dominati**: i due blocchi di
ripiego inviano il rispettivo valore a un parametro `Intero` del blocco
`unione`; la somma successiva legge soltanto quel parametro e gli usi diretti
delle definizioni dei rami restano rifiutati. L'indice massimo effettivamente
indirizzato è quindici.

PNT-0403 attua il **riuso locale nella continuazione dell'unione**: il ramo
falso inoltra direttamente il valore dominante, il blocco `unione` lo riceve
insieme al valore del ramo vero e il parametro tipato alimenta due somme
dipendenti. L'indice massimo effettivamente indirizzato resta quindici.

PNT-0404 attua **due componenti nella stessa unione**: ciascun predecessore
invia due argomenti `Intero` ordinati, `unione` li riceve in due parametri
distinti e la parte posteriore copia ogni argomento nella posizione
corrispondente. L'indice massimo effettivamente indirizzato resta quindici.

PNT-0405 attua **un risultato composto attraverso l'unione**: ciascun
predecessore invia un argomento logico `Somma[Intero,Intero]`, `unione` lo
riceve in un parametro composto e la parte posteriore copia separatamente
variante e contenuto prima del salto. L'indice massimo effettivamente
indirizzato resta quindici.

PNT-0406 attua **due risultati locali composti**: due chiamate nullarie
producono destinazioni `Somma[Intero,Intero]` distinte, conservate nei legami
zero e uno e analizzate in ordine in due blocchi dominati. Il profilo resta
entro il contratto corrente senza aumentare il limite di celle.

PNT-0407 attua **l'inoltro di due risultati composti**: `principale` passa le
due destinazioni alla funzione binaria `gestisce`; il primo valore occupa
`X0`/`X1`, il secondo `X2`/`X3` e il consumatore li copia in destinazioni
parametriche distinte prima delle due analisi totali. Codifiche e soglie
restano quelle correnti.

PNT-0408 attua **il ripiego scalare nell'inoltro di due risultati**:
`principale` aggiunge un terzo argomento `Intero`, conservato in `X4` e copiato
nel parametro scalare di indice due. Il valore alimenta soltanto il blocco di
errore del secondo risultato; le due coppie composte restano distinte in
`X0`…`X3` e codifiche e soglie non cambiano.

PNT-0409 attua **due verifiche parametriche con risultati inoltrati**:
`verificaSintassi` e `verificaTipi` ricevono un codice in `X0`, producono una
somma in `X0`/`X1` attraverso due rami e un'unione interna e la restituiscono
al chiamante. Il parametro d'ingresso domina il ramo d'errore ed è riusato
direttamente, così le produttrici restano entro sedici celle senza cambiare
soglie. I due risultati raggiungono poi il consumatore ternario di PNT-0408.

PNT-0410 attua **due verifiche di fase con valore atteso e osservato**:
`verificaSintassi` e `verificaTipi` ricevono il riferimento in `X0` e la
misura in `X1`, confrontano i parametri e, in caso di differenza, iniettano
direttamente la misura nella somma restituita. La RI conserva sette
destinazioni virtuali per produttrice; il ritorno in `X0`/`X1` e il consumatore
ternario restano invariati.

PNT-0411 attua **due osservazioni di fase scalari calcolate**:
`osservaSintassi` e `osservaTipi` sono funzioni nulle e pure che sommano due
letterali e restituiscono lo scalare in `X0`. `principale` conserva l'ordine
costante, chiamata all'osservatore e chiamata alla verifica per ciascuna fase;
le verifiche e il consumatore restano quelli di PNT-0410. Il profilo dimostra
il confine di chiamata annidata ma non rappresenta ancora fasi reali di
`talec`.

La sezione seguente conserva la cronologia dei varchi già attuati; per lo stato
normativo corrente fa fede l'indice PNT.

Il varco di **ambiti lessicali e controllo condizionale** è ora attuato come
profilo canonico PNT-0321: una condizione valuta soltanto il ramo scelto e ogni
ramo delimita la visibilità dei propri legami. Il blocco è insieme unità di
ambito e unità di flusso.

| Quesito | Risposta del prossimo varco |
| --- | --- |
| Nuova classe di programmi | Programmi che prendono decisioni, evitano computazioni non selezionate e mantengono nomi locali ai rami |
| Nuova proprietà del compilatore | Blocchi, archi di controllo, unioni, risoluzione lessicale e verifica dei tipi per ramo diventano rappresentabili e verificabili |
| Avanzamento verso `talec` in TALE | Lexer, parser, diagnostiche e trasformazioni del compilatore possono esprimere decisioni reali e stato temporaneo circoscritto |

La selezione pura di PNT-0320 resta distinta e non viene reinterpretata
retroattivamente.

Il varco di **iterazione limitata con riduzione immutabile** è ora attuato come
profilo canonico PNT-0322. Rende esprimibili visite e riduzioni finite,
rappresenta intestazioni e archi all'indietro e conserva terminazione
strutturale, senza introdurre mutazione generale.

Il varco di **struttura dati minima indicizzabile** è **Accettato**
(PNT-0323, [#348](https://github.com/gpicchiarelli/TALE/issues/348)): una
coppia letterale, lunghezza normalizzata e accesso totale con ripiego
attraversano `T0D1`, AArch64, TALO e Mach-O nel profilo `talec-funzioni*`.

Il varco di **vettore immutabile nominabile** è **Accettato**
(PNT-0324, [#348](https://github.com/gpicchiarelli/TALE/issues/348)): da uno a
tre membri `u16`, lunghezza e accesso totale attraversano `T0A1`, un
descrittore `u64` nel frame, AArch64, TALO e Mach-O nel profilo
`talec-funzioni*`.

Il varco di **passaggio esplicito del vettore per valore** è **Accettato**
(PNT-0325, [#348](https://github.com/gpicchiarelli/TALE/issues/348)): il
descrittore compatto attraversa `T0P1`, entra in
`X0` per valore e resta osservabile nel chiamato senza alias, fino al Mach-O
nel profilo `talec-funzioni*`.

Il varco di **memoria posseduta nel frame** è **Accettato**
(PNT-0326, [#349](https://github.com/gpicchiarelli/TALE/issues/349)): un quarto
membro oltrepassa il descrittore compatto; la parola posseduta attraversa
`T0M1`, frontend, backend e VM Seed, con durata locale e nessun alias, fino al
Mach-O nel profilo `talec-funzioni*`. Il ritorno di aggregati resta fuori
perimetro.

PNT-0424 **Bozza** attua inoltre la fusione candidata nello stesso ingresso
scalare e nella stessa RIG1 dei grafi precedenti: `T0M1` resta soltanto oracolo
di migrazione, il tipo posseduto `6` non attraversa firme o chiamate e la cella
di frame raggiunge TALO/Mach-O con accesso e lunghezza entrambi pari a 42.

Il varco di **prestito immutabile limitato alla chiamata** è **Accettato**
(PNT-0327, [#349](https://github.com/gpicchiarelli/TALE/issues/349)):
`presta(dati)` attraversa `T0R1`, conserva il proprietario, passa in `X0` una
vista di sola lettura e ne termina la durata al ritorno, fino al Mach-O nel
profilo `talec-funzioni*`.

PNT-0425 **Bozza** attua inoltre la fusione candidata del medesimo prestito nel
percorso comune: T0R1 resta oracolo di migrazione, il proprietario tipo `6`
soddisfa un parametro formale tipo `7` soltanto nell'arco di chiamata e il
backend materializza l'indirizzo senza inserirlo in T0Z1 o RIG1. Accesso,
lunghezza e scelta fra due proprietari terminano con 42; copia, inoltro e fuga
restano rifiutati.

Il varco di **due prestiti immutabili simultanei** è **Accettato**
(PNT-0328, [#349](https://github.com/gpicchiarelli/TALE/issues/349)): due
proprietari distinti attraversano `T0B1`, gli indirizzi sono valutati da
sinistra a destra e passano separatamente in `X0` e `X1`, fino al Mach-O nel
profilo `talec-funzioni*`; alias duplicati, omissioni di `presta` e vettori
compatti sono rifiutati.

PNT-0426 **Bozza** attua inoltre la fusione candidata nella catena comune:
T0B1 resta oracolo di migrazione, due proprietari distinti attraversano
T0Z1/RIG1 e il backend materializza gli indirizzi soltanto in `X0`/`X1`.
Somma e ordine degli argomenti terminano con 42; alias duplicati, tipo errato,
omissione e posizione corrotta restano rifiutati.

Il varco di **vista byte immutabile con lunghezza esplicita** è Accettato con
PNT-0354 e attuato nel prodotto Seed: un vettore locale di quattro byte resta
posseduto dal chiamante, mentre `presta(dati)` e una lunghezza letterale `1…4`
attraversano `T0W1` e RIM1 profilo 9 in `X0`/`X1`. L'operazione 32 totalizza
l'accesso rispetto al limite dinamico e il prestito termina al ritorno.

Il varco di **lunghezza byte composta verificata** è Accettato con PNT-0355 e
attuato nello stesso `T0W1`/RIM1 profilo 9: `1 più 0` e `1 più 1` restano
operazioni osservabili, mentre frontend e validatore RIM1 provano staticamente
che il risultato appartenga a `1…4`. Il valore calcolato raggiunge `X1` senza
saturazione o normalizzazione nascosta.

Il varco di **legame immutabile di lunghezza verificato** è Accettato con
PNT-0356 e attuato nello stesso profilo: `limite = 1 più 1` produce una
definizione `15`, il punto d'uso resta una lettura locale `16` e il validatore
RIM1 ricostruisce la prova dalla definizione. La parte posteriore carica realmente la
cella del frame in `X1`. Il prodotto è inoltre separato al confine RIM1: il
primo stadio da 50.559 byte emette 421 byte osservabili. PNT-0357 definisce
l'involucro seedbc che riceve quegli stessi byte come file esterno; il secondo
stadio da 30.495 byte li valida nel prodotto e produce Mach-O byte-identico al
monolite storico da 64.780 byte. L'ambiente ospitante materializza soltanto i
byte e non interpreta RIM1.

Il varco di **collegamento separato minimo** è **Accettato**
(PNT-0329, [#350](https://github.com/gpicchiarelli/TALE/issues/350)): libreria e
principale sono TALO v1 distinti, il riferimento `_incrementa` resta esterno
fino al linker e una `AARCH64_CALL26` viene risolta deterministicamente fino al
Mach-O. La sintassi sorgente resta deliberatamente fuori dal perimetro della
sola PNT-0329 ed è affrontata separatamente da PNT-0330.

Il varco di **moduli sorgente minimi** è **Accettato**
(PNT-0330, [#350](https://github.com/gpicchiarelli/TALE/issues/350)): `modulo
matematica` esporta `incrementa(Intero)`, `modulo applicazione` dichiara `usa
matematica.incrementa`, e i due file attraversano compilazioni distinte, due
TALO, collegamento e VM fino all'uscita `42`. La codifica generale dei nomi e
le interfacce con più simboli restano fuori.

PNT-0427 **Bozza** fonde inoltre questo primo caso nel comando comune senza
sostituire la prova Accettata di compilazione separata: le due unità restano
distinte durante la convalida, il solo uso qualificato viene risolto e una
RIG1 ordinaria da 131 byte attraversa backend e collegatore comuni fino
all'uscita `42`. Il frontend Seed dedicato misura 3.069 byte.

Il varco di **interfaccia ordinata a due simboli** è **Accettato**
(PNT-0331, [#350](https://github.com/gpicchiarelli/TALE/issues/350)):
`incrementa` e `raddoppia` conservano ordine e identità in due simboli esterni
e due `CALL26`, risolte rispettivamente in `BL +4` e `BL +5`, fino al Mach-O.

Il varco di **interfaccia binaria parametrica** è **Accettato**
(PNT-0332, [#350](https://github.com/gpicchiarelli/TALE/issues/350)): la
libreria produce TALI v1, il principale la valida e risolve per nome le due
dipendenze; un terzo record compatibile è accettato senza cambiare l'oggetto,
fino al Mach-O.

Il varco di **codegen guidato dall'interfaccia** è **Accettato**
(PNT-0333, [#351](https://github.com/gpicchiarelli/TALE/issues/351)):
invertendo gli importi, la tabella simboli passa a
`[_raddoppia,_incrementa]` e le rilocazioni a `[1,0]`; il linker risolve per
nome lo stesso payload `BL +4`, `BL +5`, fino al Mach-O. Restano fuori il
ciclo di parsing e codegen e le firme generali parametrizzati su quantità
arbitrarie.

Il varco di **importi parametrici guidati da TALI** è **Accettato**
(PNT-0334, [#351](https://github.com/gpicchiarelli/TALE/issues/351)): un ciclo
raccoglie una o due dipendenze e governa simboli, stringhe, rilocazioni e
offset TALO, fino al Mach-O. Una TALI a un record basta al modulo che usa
soltanto `incrementa` o soltanto `raddoppia`; i TALO risultano di 261 o 260
byte, contro 320 per due importi. Restano chiusi il catalogo dei
nomi e la firma unaria intera.

Il varco di **firme nullarie nell'interfaccia TALI** è **Accettato**
(PNT-0335, [#351](https://github.com/gpicchiarelli/TALE/issues/351)): la
libreria espone due procedure unarie e `costante()` nullaria; il consumatore
verifica arità e tipo parametro nel record prima di emettere un TALO che
inizia direttamente con `CALL26`. TALI, due TALO e Mach-O attraversano la VM
fino a `42`.

Il varco di **firma binaria omogenea** è **Accettato**
(PNT-0336, [#351](https://github.com/gpicchiarelli/TALE/issues/351)) e attuato nel
prodotto Seed: `somma(20, 22)` è validata contro l'arità due TALI, dispone i
valori in `X0`/`X1` e raggiunge `_somma` tramite `CALL26`. Restano fuori arità
oltre due e tipi eterogenei.

Il varco di **tre moduli guidati da due interfacce** è **Accettato**
(PNT-0337, [#352](https://github.com/gpicchiarelli/TALE/issues/352)) e
attuato nel prodotto Seed: `algebra` e `matematica` producono TALI autonome;
`applicazione` compone `somma(incrementa(19), 22)` e il linker risolve due
`CALL26` attraverso tre TALO. Restano fuori grafi e quantità arbitrarie.

Il varco di **dipendenza transitiva fra moduli** è **Accettato**
(PNT-0338, [#352](https://github.com/gpicchiarelli/TALE/issues/352)) e
attuato nel prodotto Seed: `matematica` consuma la TALI di `algebra`, conserva
due `CALL26` verso `_incrementa` nel proprio TALO ed espone `duevolte`; il
principale importa soltanto quest'ultima procedura. Il linker risolve chiamate
originate sia dal principale sia dalla libreria non foglia e il Mach-O termina
42. Restano fuori il grafo arbitrario, i cicli e l'ordinamento automatico.

Il varco di **grafo a diamante** è **Accettato**
(PNT-0339, [#352](https://github.com/gpicchiarelli/TALE/issues/352)) e attuato nel prodotto
Seed: `matematica` e `calcolo` consumano la stessa TALI `algebra`, espongono
interfacce autonome e sono entrambe consumate dal principale. Quattro TALO e
sette `CALL26` attraversano il linker e la Seed VM fino all'uscita 42. Restano
fuori quantità arbitrarie, cicli e ordinamento topologico automatico.

Il varco di **ordine indipendente degli oggetti** è **Accettato**
(PNT-0340, [#352](https://github.com/gpicchiarelli/TALE/issues/352)) e
attuato nel prodotto Seed: i quattro TALO del diamante sono classificati per
identità e contenuto, normalizzati e collegati nello stesso Mach-O per ordini
non topologici; duplicati, mancanti ed estranei sono rifiutati.

Il varco di **pacchetto auto-delimitante** è **Accettato**
(PNT-0341, [#353](https://github.com/gpicchiarelli/TALE/issues/353)) e attuato nel
prodotto Seed: TALP v1 raccoglie i quattro TALO in un solo ingresso binario,
valida intestazione, lunghezze e consumo completo, quindi conserva la
normalizzazione e il Mach-O deterministico del profilo precedente.

Il varco di **pacchetto parametrico** è **Accettato**
(PNT-0342, [#353](https://github.com/gpicchiarelli/TALE/issues/353)) e attuato nel
prodotto Seed: TALP v2 deriva da `N` una tabella di due, tre o quattro
lunghezze, seleziona il profilo chiuso corrispondente e normalizza ogni insieme
per contenuto. Tre invocazioni Seed VM producono tre Mach-O con uscita 42.

Il varco di **grafo derivato dai metadati** è **Accettato**
(PNT-0343, [#353](https://github.com/gpicchiarelli/TALE/issues/353)) e attuato
nel prodotto Seed per il diamante chiuso: il linker valida le sezioni
`SIMBOLI`/`STRINGHE`, ricava ruoli da importi e definizioni, normalizza gli
oggetti e conserva una verifica integrale distinta prima del Mach-O. La Seed VM
produce 20.480 byte con uscita 42.

Il varco di **ordinamento topologico** è **Accettato**
(PNT-0344, [#353](https://github.com/gpicchiarelli/TALE/issues/353)) e attuato nel
prodotto Seed per quattro TALO: ogni importo si risolve univocamente, i nodi
pronti sono ordinati per nome della definizione e uno stallo residuo rifiuta il
ciclo. Rinomine coerenti possono cambiare deterministicamente lo spareggio;
l'emissione resta limitata al diamante chiuso.

Il varco di **piano topologico parametrico** è **Accettato**
(PNT-0345, [#354](https://github.com/gpicchiarelli/TALE/issues/354)) e
attuato nel prodotto Seed: gli stessi cicli validano e ordinano due, tre o
quattro TALO; `N` instrada poi uno dei tre emettitori già verificati. Tre
SeedBC sulla VM producono Mach-O da 20.480 byte con uscita 42.

Il varco di **pacchetto topologico** è **Accettato**
(PNT-0346, [#354](https://github.com/gpicchiarelli/TALE/issues/354)) e PNT-0349 e attuato nel
prodotto Seed: TALP v2 valida gli intervalli, estrae 2–5 TALO e li passa al
pianificatore senza classificarne prima il contenuto completo. La validazione
integrale resta nell'emettitore; tre SeedBC sulla VM producono Mach-O da 20.480
byte con uscita 42.

Il varco di **emissione generale** è **Accettato**
(PNT-0347, [#354](https://github.com/gpicchiarelli/TALE/issues/354)) e attuato nel
prodotto Seed: un solo algoritmo dispone l'ingresso e i suoi fornitori, copia
il codice e applica le rilocazioni `AARCH64_CALL26` risolte per nome. I tre
prodotti canonici restano byte-identici; una rinomina coerente dei rami produce
un layout differente e valido.

Il varco di **cinque oggetti realmente collegati** è **Accettato**
(PNT-0348, [#354](https://github.com/gpicchiarelli/TALE/issues/354)) e
attuato nel prodotto Seed: `_inizio` importa anche `_identita`, il quinto TALO
partecipa a piano, layout e rilocazione, e lo stesso emettitore copre N=2…5.
Il quarto prodotto Seed VM conserva l'uscita 42. PNT-0349 porta anche il quinto
oggetto nel percorso TALP v2: il pacchetto auto-delimitante produce lo stesso
piano, lo stesso Mach-O e la stessa uscita 42 dell'ingresso diretto.

Il varco candidato di **ingresso unificato del compilatore** è attuato da
PNT-0414 Bozza. Non rende esprimibile sintassi nuova, ma realizza una proprietà
necessaria a un compilatore concreto: un file `.tale` attraversa un solo
ingresso Seed senza che il chiamante scelga un profilo. La parte anteriore
seleziona deterministicamente la forma minima sufficiente, produce RIM1 o TFD1
e alimenta la stessa parte posteriore fino al Mach-O. Questo avvicina `talec`
scritto in TALE eliminando una decisione semantica dall'orchestrazione
ospitante; la composizione di capacità non autorizza nuovi profili. PNT-0415 Bozza realizza il primo
caso composto nel comando pubblico: sei funzioni con chiamate, parametri,
legami, calcoli e risultati composti convergono sulla stessa RIG1 da 793 byte e
terminano nativamente con 42. PNT-0416 Bozza rende generale il percorso per tre
grafi scalari, mantenendo T0Z1 interno alla parte anteriore, e aggiunge il
controllo con unione composta fino alle uscite 42/30. PNT-0417 Bozza porta
nella stessa grammatica un quarto grafo con due legami locali dipendenti:
RIG1 misura 144 byte e l'uscita resta 42. PNT-0418 Bozza aggiunge il quinto
grafo: la riduzione finita diventa una RIG1 da 230 byte con intestazione,
corpo, uscita e arco di rientro esplicito; il caso vuoto restituisce 21.
PNT-0419 Bozza aggiunge il sesto: il ciclo visita `(19, 42)` mediante indice
locale, emette `elemento_coppia_totalizzato` e produce RIG1/TALO da 234/460
byte e uscita 42; gli indici 0, 1 e fuori limite sono verificati.
PNT-0420 Bozza aggiunge il settimo: `sia dati: Vettore = vettore(19, 42)`
risolve il nome nel prodotto Seed, confluisce nelle operazioni di prodotto già
esistenti e produce RIG1 da 80 byte e uscita 42. PNT-0421 Bozza aggiunge
l'ottavo senza creare un percorso parallelo: lo stesso `dati` domina il ciclo,
`elemento_prodotto_totalizzato` lo usa con l'indice corrente e la RIG1 da 209
byte termina con 42. PNT-0422 Bozza fonde la rappresentazione col canone
PNT-0324: tre grafi da uno, due e tre elementi producono T0Z1/RIG1/TALO da
115/201/444 byte, mantengono un solo descrittore `u64` e terminano con 42.
PNT-0423 Bozza completa il passo successivo già normato da PNT-0325: il quarto
grafo vettoriale produce T0Z1/RIG1/TALO da 127/135/411 byte, passa il
descrittore in `X0` alla procedura `ultimo` e termina con 42. Cinque mutazioni
di firma, parametro, riferimento, descrittore e destinazione sono rifiutate
con `TRG1`. PNT-0424 Bozza fonde quindi la memoria posseduta: due grafi
producono T0Z1/RIG1 da 83/81 e 77/85 byte, conservano il tipo `6` nella sola
procedura proprietaria e terminano con 42. Cinque corruzioni RIG1 producono
`TRG1`. PNT-0425 Bozza fonde poi un prestito immutabile: tre grafi producono
T0Z1/RIG1/TALO da 127/135/419, 121/134/387 e 148/146/434 byte; T0R1 resta
oracolo storico, il tipo `7` è confinato al parametro del chiamato e cinque
corruzioni RIG1 producono `TRG1`. PNT-0426 Bozza fonde anche due prestiti
simultanei: due grafi producono T0Z1/RIG1/TALO da 215/185/529 e 213/183/527
byte, T0B1 resta oracolo storico e cinque ulteriori corruzioni RIG1 provano
firma, posizione, non alias, tipo e accesso. PNT-0427 Bozza fonde quindi il
primo programma modulare: due ingressi ordinati sono convalidati separatamente,
producono RIG1/TALO da 131/383 byte e raggiungono il Mach-O con uscita 42. Il
varco PNT-0428 Bozza porta invece le interfacce multi-simbolo Accettate nella
stessa invocazione senza fonderne i prodotti: TALI da 87 byte, due TALO da
216/320 byte e Mach-O restano confini separati. PNT-0429 Bozza vi integra le
permutazioni PNT-0333: i TALO principali conservano simboli e rilocazioni
`[0,1]`/`[1,0]`, mentre il collegamento per nome produce lo stesso Mach-O. Il
varco PNT-0430 Bozza applica poi il piano iterato PNT-0334: i quattro casi a
uno/due importi producono TALO principali da 260, 261 o 320 byte e lo stadio
autonomo accetta una TALI minima. PNT-0431 Bozza integra quindi PNT-0335: la
TALI mista da 108 byte governa `costante()`, il TALO principale da 259 byte
inizia con `BL` e non prepara `X0`. PNT-0432 Bozza integra PNT-0336: la TALI
da 126 byte governa `somma(20, 22)`, il TALO principale da 264 byte conserva
l'ordine degli argomenti in `X0`/`X1` e il TALO libreria misura 297 byte.
PNT-0433 Bozza integra quindi PNT-0337: due librerie producono TALI 62/60 e
TALO 173/168, il principale consuma entrambe e produce il terzo TALO da 316
byte; i cinque prodotti restano distinti. PNT-0434 Bozza integra PNT-0338:
`matematica` consuma TALI 62 di `algebra`, espone TALI 63 e produce un TALO
non foglia da 303 byte; il principale consuma soltanto quell'interfaccia e
produce il TALO da 259 byte. PNT-0435 Bozza integra PNT-0339: `matematica`
e `calcolo` consumano la stessa TALI 62, espongono TALI 63/60 e producono TALO
303/327; il principale consuma le due interfacce derivate e produce TALO 317.
I sette prodotti restano distinti. PNT-0436 Bozza integra PNT-0340: il
collegatore pubblico classifica i quattro TALO per contenuto, ne accetta le 24
permutazioni e li normalizza; il comando gli passa una quaterna non canonica.
PNT-0437 Bozza integra PNT-0341: un primo stadio Seed produce il TALP v1
canonico da 1.144 byte, un secondo riceve il solo pacchetto e valida intestazione,
lunghezze, consumo e payload. I sette prodotti restano distinti e
`oggetti.talp` è l'ottavo prodotto conservabile. PNT-0438 Bozza porta quindi
nel comando comune TALP v2 PNT-0342: i due moduli minimi, i tre indipendenti e
il diamante producono pacchetti da 450, 677 e 1.144 byte e usano lo stesso
consumatore Seed. PNT-0439 Bozza integra PNT-0343 nel caso `N=4`: i ruoli del
diamante derivano da `SIMBOLI`/`STRINGHE` prima dell'autenticazione integrale.
PNT-0440 Bozza integra quindi PNT-0344: lo stesso confine costruisce il piano
topologico stabile e rifiuta i cicli. PNT-0441 integra quindi PNT-0345:
`N=2`, `N=3` e `N=4` usano lo stesso algoritmo topologico e il conteggio
seleziona l'emettitore verificato soltanto dopo il piano. PNT-0442 integra
PNT-0346 e PNT-0347: il prodotto topologico delimita gli oggetti e calcola il
piano, poi un solo emettitore generale deriva layout e `CALL26`. TALI e TALO
restano autonomi. PNT-0443 rende quindi T0Z1 il confine comune delle parti
anteriori scalare e composta, prima dello stesso abbassatore RIG1. PNT-0444
rende poi parametriche le prime due dichiarazioni della classe PNT-0405:
nomi, riferimenti e dimensioni provengono dal sorgente e attraversano T0Z1 e
RIG1. PNT-0445 applica la stessa analisi ai due osservatori PNT-0411 e porta
entrambe le somme nel costruttore T0Z1 comune. PNT-0446 completa i due
verificatori e il consumatore, lasciando fisso soltanto `principale`. PNT-0447
estrae quindi una tabella nominale comune a PNT-0405/PNT-0406/PNT-0411 e rende
parametrici i due produttori locali PNT-0406. PNT-0448 raccoglie quindi le tre
testate della stessa classe in una tabella interna da 24 byte prima di leggere
i corpi delimitati; la precedenza nominale non dipende più dalla validità di un
corpo precedente. PNT-0449 generalizza quindi i due corpi osservatore PNT-0411:
la forma postfix, l'albero T0Z1 e le istruzioni RIG1 sono derivati dai percorsi
aritmetici comuni, senza aggiungere un profilo, un tipo o un formato. Il
passo PNT-0450 applica poi un ambiente locale concreto: ciascun osservatore può
calcolare un `Intero` una volta e riusarlo nel corpo, conservando in RIG1 la
stessa destinazione virtuale. PNT-0451 aggiunge un secondo `Intero` che deve
dipendere dal primo e deve essere consumato dal corpo, conservando in RIG1
ordine, dominanza e singola valutazione. PNT-0452 porta quindi l'ambiente in
una fase parametrica aggiungendo un parametro `Intero` distinto dai locali, lo carica
una volta in RIG1 e lo inoltra da `principale` con una chiamata unaria; il
letterale già disponibile è riusato quando equivalente. PNT-0453 calcola nel
frontend Seed una misura aritmetica chiusa e la piega nel medesimo letterale
T0Z1 canonico. PNT-0454 conserva quindi una somma locale nel chiamante:
T0Z1 ne espone il legame e RIG1 ne riusa la destinazione in due chiamate dopo
una sola valutazione. PNT-0455 antepone una base locale, conserva in T0Z1 la
dipendenza `base più base` e riusa in RIG1 una sola definizione della base e una
sola definizione della misura. PNT-0456 sposta infine la base nel parametro
della coordinatrice: `principale` passa il valore, la misura resta calcolata una
volta e alimenta entrambe le osservazioni. PNT-0457 risolve quindi per ambito i
nomi di coordinatrice, parametro, misura e risultati, conservando soltanto i
nomi previsti da T0Z1/RIG1. PNT-0458 deriva infine cardinalità, indici e
componenti per una coordinatrice con zero o una misura locale: il caso diretto
usa il parametro come valore di fase. PNT-0459 compone quindi l'argomento
dell'involucro da vettore compatto e accesso totalizzato, riusando i nodi e le
operazioni già vigenti. PNT-0460 applica a tale valore il secondo osservatore e
ne inoltra il risultato alla coordinatrice con due chiamate canoniche. PNT-0461
risolve nominalmente anche il primo osservatore, conserva l'indice `0` in
T0Z1/RIG1 e rende osservabile la trasformazione `1 → 7`. PNT-0462 separa
quindi quel ruolo: `preparaFase` attraversa T0Z1/RIG1 come ottava procedura,
agli indici `5`/`6`, senza nuovi formati. PNT-0463 ne rende strutturata
l'uscita: il prodotto binario viene costruito nella fase, passato per valore e
proiettato nella coordinatrice. PNT-0464 proietta entrambe le componenti dello
stesso prodotto e usa la prima nel cammino sintattico e la seconda nel cammino
dei tipi, mantenendo la prima anche come ripiego. PNT-0465 rende strutturato
l'esito della coordinatrice: entrambi i cammini producono `RisultatoIntero`, la
selezione ne restituisce uno e soltanto `principale` applica il recupero
totalizzato. Il prossimo passo estende questa propagazione alle altre grammatiche
o separa un ulteriore stadio. PNT-0466 realizza quest'ultima proprietà nel
chiamante: l'esito attraversa `combina` insieme a `errore(0)` e al ripiego
zero, senza cambiare le otto procedure del documento. PNT-0467 sostituisce il
carico neutro del secondo esito con il risultato di `sondaSintassi(1)`,
conservando una sola valutazione scalare prima della costruzione composta.
PNT-0468 sostituisce anche il ripiego finale zero con `sondaTipi(1)`: la
seconda chiamata è ordinata dopo la costruzione composta, riusa il letterale
uno e alimenta il terzo argomento della totalizzazione senza nuovi formati.
PNT-0469 sostituisce la costruzione composta diretta del secondo esito con
`controllaSintassi(0, sondaSintassi(1))`: la sonda scalare e il verificatore
binario restano nodi distinti e ordinati nel grafo SSA.
PNT-0470 sostituisce il ripiego scalare diretto con
`recupera(controllaTipi(0, sondaTipi(1)), 1)`: il secondo esito verificato
attraversa `salta_somma`, i due bracci e un parametro di unione prima di
raggiungere `combina` come scalare.
PNT-0471 separa la produzione da quel recupero: `principale` conserva il
`RisultatoIntero` in `r`, T0Z1 risolve il locale zero e RIG1 riusa la singola
definizione SSA nel medesimo grafo a quattro blocchi.
PNT-0472 rende il riuso strutturato: lo stesso `r` alimenta sia il secondo
argomento di `combina` sia `recupera(r, 1)`. I due riferimenti T0Z1 risolvono
il locale zero e una sola definizione SSA attraversa entrambi i consumatori.

| Quesito | Risposta del varco PNT-0422 |
| --- | --- |
| Nuova classe di programmi | Riduzioni finite che visitano una piccola tabella immutabile da uno a tre elementi |
| Nuova proprietà del compilatore | Un solo descrittore tipato attraversa legame, ciclo, RIG1 e selezione AArch64 senza trasformarsi in prodotto o memoria |
| Avanzamento verso `talec` in TALE | Classificatori e tabelle finite possono essere rappresentati nella catena comune prima delle sequenze dinamiche |

| Quesito | Risposta del varco PNT-0423 |
| --- | --- |
| Nuova classe di programmi | Procedure che ricevono una piccola tabella immutabile e ne leggono un elemento totalizzato |
| Nuova proprietà del compilatore | Il tipo vettore resta identico in sorgente, T0Z1, firma RIG1, valore virtuale e ABI `X0` |
| Avanzamento verso `talec` in TALE | Tabelle di classificazione finite possono essere condivise fra fasi senza memoria o alias nascosti |

| Quesito | Risposta del varco PNT-0424 |
| --- | --- |
| Nuova classe di programmi | Procedure con una tabella locale immutabile di quattro interi e accesso totalizzato |
| Nuova proprietà del compilatore | La RIG1 distingue il descrittore copiabile dalla cella posseduta e ne impedisce la fuga |
| Avanzamento verso `talec` in TALE | Tabelle di fase più grandi del descrittore immediato possono vivere nel frame senza allocatore o alias |

| Quesito | Risposta del varco PNT-0425 |
| --- | --- |
| Nuova classe di programmi | Procedure che consultano una tabella posseduta dal chiamante senza copiarla |
| Nuova proprietà del compilatore | Proprietario e vista hanno tipi RIG distinti e l'indirizzo esiste soltanto nell'ABI della chiamata |
| Avanzamento verso `talec` in TALE | Tabelle di fase possono essere consultate da analizzatori ausiliari con durata verificata staticamente |

| Quesito | Risposta del varco PNT-0426 |
| --- | --- |
| Nuova classe di programmi | Procedure che correlano due tabelle possedute e distinte senza copiarle |
| Nuova proprietà del compilatore | Non alias e ordine dei due prestiti sono conservati fino ai registri ABI `X0`/`X1` |
| Avanzamento verso `talec` in TALE | Una fase ausiliaria può confrontare una tabella d'ingresso e una di riferimento con durate verificate |

| Quesito | Risposta del varco PNT-0427 |
| --- | --- |
| Nuova classe di programmi | Il comando comune compila due unità con esportazione e uso qualificato dichiarati |
| Nuova proprietà del compilatore | La risoluzione modulare produce la stessa RIG1 verificata dei programmi non modulari |
| Avanzamento verso `talec` in TALE | Parte anteriore, verificatore e parte posteriore possono essere organizzati in unità senza scegliere un prodotto di profilo diverso |

| Quesito | Risposta del varco PNT-0428 |
| --- | --- |
| Nuova classe di programmi | Due unità pubblicano e consumano due procedure qualificate nella stessa invocazione |
| Nuova proprietà del compilatore | TALI e i due TALO restano prodotti distinti, osservabili e byte-identici al canone Accettato |
| Avanzamento verso `talec` in TALE | Un modulo del compilatore può dipendere da più servizi senza selezionare un eseguibile dedicato |

| Quesito | Risposta del varco PNT-0429 |
| --- | --- |
| Nuova classe di programmi | Due unità con importi qualificati riordinabili senza cambiare la composizione delle chiamate |
| Nuova proprietà del compilatore | Il TALO conserva l'ordine sorgente, ma le destinazioni sono risolte integralmente per nome |
| Avanzamento verso `talec` in TALE | I moduli del compilatore possono riorganizzare le dipendenze senza dipendere dalla posizione nei prodotti intermedi |

| Quesito | Risposta del varco PNT-0430 |
| --- | --- |
| Nuova classe di programmi | Principali modulari che usano soltanto uno dei due servizi disponibili oppure entrambi in qualunque ordine |
| Nuova proprietà del compilatore | Piano, simboli, rilocazioni e layout TALO sono derivati in Seed dagli importi effettivi |
| Avanzamento verso `talec` in TALE | Un modulo del compilatore può dichiarare soltanto le dipendenze realmente consumate senza scegliere un prodotto diverso |

| Quesito | Risposta del varco PNT-0431 |
| --- | --- |
| Nuova classe di programmi | Moduli che consumano un servizio nullario intero accanto a trasformazioni unarie |
| Nuova proprietà del compilatore | L'arità TALI convalida la forma della chiamata e impedisce un argomento `X0` sintetico |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono esporre interrogazioni senza ingresso attraverso la stessa compilazione separata |

| Quesito | Risposta del varco PNT-0432 |
| --- | --- |
| Nuova classe di programmi | Moduli che consumano un servizio binario intero fra unità compilate separatamente |
| Nuova proprietà del compilatore | La firma TALI convalida due argomenti e ne conserva l'ordine nei registri `X0`/`X1` |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono combinare due valori attraverso un'interfaccia di modulo verificata |

| Quesito | Risposta del varco PNT-0433 |
| --- | --- |
| Nuova classe di programmi | Applicazioni che compongono servizi esportati da due unità compilate separatamente |
| Nuova proprietà del compilatore | Due TALI vengono validate separatamente e tre TALO vengono collegati per nome |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono vivere in più unità con dipendenze osservabili e verificabili |

| Quesito | Risposta del varco PNT-0434 |
| --- | --- |
| Nuova classe di programmi | Applicazioni costruite sopra due strati di libreria compilati separatamente |
| Nuova proprietà del compilatore | Una libreria consuma una TALI e conserva rilocazioni nel proprio TALO fino al collegamento |
| Avanzamento verso `talec` in TALE | Le fasi del compilatore possono essere stratificate senza concentrare tutte le dipendenze nel principale |

| Quesito | Risposta del varco PNT-0435 |
| --- | --- |
| Nuova classe di programmi | Applicazioni composte da due librerie che condividono una dipendenza |
| Nuova proprietà del compilatore | Una TALI alimenta due compilazioni indipendenti e quattro TALO convergono sulla stessa definizione |
| Avanzamento verso `talec` in TALE | Fasi sorelle possono riusare servizi comuni mantenendo confini separati e verificabili |

| Quesito | Risposta del varco PNT-0436 |
| --- | --- |
| Nuova classe di programmi | Il diamante modulare quando gli oggetti compilati raggiungono il collegatore in ordine non topologico |
| Nuova proprietà del compilatore | Identità completa e dimensione, non posizione, determinano il ruolo dei quattro TALO |
| Avanzamento verso `talec` in TALE | Il coordinatore non deve conoscere la topologia dei prodotti già compilati; classificazione e normalizzazione restano nello stadio Seed |

| Quesito | Risposta del varco PNT-0437 |
| --- | --- |
| Nuova classe di programmi | Il diamante modulare quando la collezione di oggetti attraversa il confine fra strumenti come un solo artefatto binario |
| Nuova proprietà del compilatore | Seed produce TALP v1 e il linker Seed ne valida delimitazione, consumo completo e identità degli oggetti |
| Avanzamento verso `talec` in TALE | Il coordinatore non deve conoscere cardinalità, offset o ruoli degli ingressi del linker; trasferisce soltanto il pacchetto osservabile |

| Quesito | Risposta del varco PNT-0438 |
| --- | --- |
| Nuova classe di programmi | I programmi modulari Accettati a due, tre e quattro TALO quando attraversano lo stesso confine parametrico |
| Nuova proprietà del compilatore | Seed deriva da `N` intestazione, tabella, estrazione e collegamento TALP v2 senza appiattire i moduli |
| Avanzamento verso `talec` in TALE | Tre percorsi di trasporto convergono su un produttore e un consumatore Seed; il coordinatore sceglie soltanto l'arità |

| Quesito | Risposta del varco PNT-0439 |
| --- | --- |
| Nuova classe di programmi | Nessuna: il diamante chiuso già esprimibile attraversa la catena comune con il piano derivato dai propri TALO |
| Nuova proprietà del compilatore | Importi e definizioni nelle sezioni `SIMBOLI`/`STRINGHE`, non l'identità binaria iniziale, determinano i quattro ruoli prima dell'autenticazione |
| Avanzamento verso `talec` in TALE | Il prodotto Seed PNT-0343 entra nel percorso invocabile e il coordinatore non incorpora la topologia del pacchetto |

| Quesito | Risposta del varco PNT-0440 |
| --- | --- |
| Nuova classe di programmi | Nessuna: resta il diamante chiuso già esprimibile |
| Nuova proprietà del compilatore | Il percorso pubblico risolve importi e definizioni, costruisce un piano topologico con spareggio lessicografico e rifiuta i cicli |
| Avanzamento verso `talec` in TALE | Il pianificatore Seed PNT-0344 entra nella catena reale e sostituisce il catalogo iniziale di ruoli senza spostare semantica nell'ospite |

| Quesito | Risposta del varco PNT-0441 |
| --- | --- |
| Nuova classe di programmi | Nessuna: restano i tre insiemi modulari chiusi PNT-0342 già esprimibili |
| Nuova proprietà del compilatore | Il percorso pubblico usa un solo pianificatore topologico deterministico per ogni TALP v2 con `N=2…4` |
| Avanzamento verso `talec` in TALE | Il prodotto Seed PNT-0345 entra nella catena reale e rimuove dall'adattatore la scelta fra pianificazione specializzata e classificazione iniziale |

| Quesito | Risposta del varco PNT-0442 |
| --- | --- |
| Nuova classe di programmi | Nessuna: restano i tre insiemi modulari chiusi PNT-0342 già esprimibili |
| Nuova proprietà del compilatore | Il percorso pubblico usa il prodotto topologico PNT-0346 e un solo emettitore generale PNT-0347 per ogni TALP v2 con `N=2…4` |
| Avanzamento verso `talec` in TALE | Parser del pacchetto, delimitazione, piano, layout e `CALL26` sono ora nel percorso invocabile Seed; l'adattatore non sceglie più un emettitore storico |

| Quesito | Risposta del varco PNT-0443 |
| --- | --- |
| Nuova classe di programmi | Nessuna: restano i grafi scalari e le due classi composte già esprimibili |
| Nuova proprietà del compilatore | Le parti anteriori scalare e composta producono entrambe T0Z1 e condividono un solo abbassatore Seed verso RIG1 |
| Avanzamento verso `talec` in TALE | L'albero tipato e i riferimenti risolti della classe composta diventano un prodotto di fase verificabile prima della RI |

| Quesito | Risposta del varco PNT-0444 |
| --- | --- |
| Nuova classe di programmi | Ridenominazioni alfabetiche della coppia produttore/inoltro nel controllo composto PNT-0405 |
| Nuova proprietà del compilatore | La parte anteriore legge dichiarazioni, risolve due chiamate e deriva record T0Z1/RIG1 di dimensione variabile |
| Avanzamento verso `talec` in TALE | Una tabella nominale minima sostituisce i simboli incorporati in un percorso invocabile fino al Mach-O |

| Quesito | Risposta del varco PNT-0445 |
| --- | --- |
| Nuova classe di programmi | Ridenominazioni alfabetiche dei due osservatori nullari nella composizione PNT-0411 |
| Nuova proprietà del compilatore | La parte anteriore risolve due chiamate, deriva record T0Z1/RIG1 variabili e riusa un solo costruttore di somma |
| Avanzamento verso `talec` in TALE | L'analisi nominale attraversa ora entrambe le classi composte e due espressioni non dipendono più da costruttori incorporati distinti |

| Quesito | Risposta del varco PNT-0446 |
| --- | --- |
| Nuova classe di programmi | Ridenominazioni alfabetiche indipendenti di tutte le cinque funzioni non d'ingresso PNT-0411 |
| Nuova proprietà del compilatore | La parte anteriore associa sei dichiarazioni e cinque chiamate e deriva tutti i record nominali T0Z1/RIG1 |
| Avanzamento verso `talec` in TALE | Solo il ruolo pubblico `principale` resta fisso nella più ampia classe composta della parte anteriore |

| Quesito | Risposta del varco PNT-0447 |
| --- | --- |
| Nuova classe di programmi | Ridenominazioni alfabetiche indipendenti dei due produttori nullari PNT-0406 |
| Nuova proprietà del compilatore | Una tabella compatta di intervalli sorgente controlla unicità e risolve riferimenti in tre grammatiche composte |
| Avanzamento verso `talec` in TALE | Un'altra coppia di simboli applicativi cessa di essere incorporata e l'analisi nominale diventa infrastruttura condivisa |

| Quesito | Risposta del varco PNT-0448 |
| --- | --- |
| Nuova classe di programmi | Nessuna: la classe PNT-0406 resta invariata e conserva gli stessi prodotti validi |
| Nuova proprietà del compilatore | Tutte le testate e gli intervalli sono raccolti prima che un corpo venga interpretato; duplicati e sintassi hanno precedenza deterministica |
| Avanzamento verso `talec` in TALE | La raccolta dei simboli diventa una fase Seed distinta e verificabile, riusabile da future grammatiche quando necessario |

| Quesito | Risposta del varco PNT-0449 |
| --- | --- |
| Nuova classe di programmi | Osservatori nullari con espressioni finite di letterali combinate da `più`, `meno` e `per` |
| Nuova proprietà del compilatore | Parser, costruttore T0Z1 e abbassatore RIG1 comuni derivano corpi, dimensioni e valori virtuali variabili |
| Avanzamento verso `talec` in TALE | Calcoli composti per offset, conteggi e limiti possono attraversare la parte anteriore composta senza costruttori rigidi |

| Quesito | Risposta del varco PNT-0450 |
| --- | --- |
| Nuova classe di programmi | Osservatori nullari con un risultato `Intero` intermedio nominato e riusato nel corpo |
| Nuova proprietà del compilatore | L'ambiente locale comune attraversa analisi, T0Z1 e RIG1 conservando una singola valutazione come grafo ad assegnazione singola statica (SSA) |
| Avanzamento verso `talec` in TALE | Conteggi, offset o esiti di analisi possono essere calcolati una volta e consumati più volte da uno stadio |

| Quesito | Risposta del varco PNT-0451 |
| --- | --- |
| Nuova classe di programmi | Osservatori nullari con due risultati intermedi `Intero`, il secondo derivato dal primo |
| Nuova proprietà del compilatore | L'ambiente cresce in ordine lessicale e il DAG RIG1 conserva la catena di dipendenze con usi dominati e singola valutazione |
| Avanzamento verso `talec` in TALE | Una fase può calcolare una misura, derivarne una seconda e usare il valore derivato senza duplicare il lavoro |

| Quesito | Risposta del varco PNT-0452 |
| --- | --- |
| Nuova classe di programmi | Osservatori con un parametro `Intero`, fino a due risultati intermedi dipendenti e chiamata con argomento letterale |
| Nuova proprietà del compilatore | Parametro e locali attraversano ambienti distinti ma componibili; firma, riferimento e chiamata concordano in T0Z1/RIG1 |
| Avanzamento verso `talec` in TALE | Una routine di fase può ricevere una misura scalare e derivarne osservazioni nominate senza incorporare il dato nel corpo |

| Quesito | Risposta del varco PNT-0453 |
| --- | --- |
| Nuova classe di programmi | Chiamate agli osservatori con argomento aritmetico chiuso nel dominio `0…65535` |
| Nuova proprietà del compilatore | Il frontend Seed valuta una misura statica e la canonizza nel letterale T0Z1 equivalente prima dell'abbassamento |
| Avanzamento verso `talec` in TALE | Una routine di fase può ricevere una misura derivata dal chiamante, non soltanto una costante incorporata |

| Quesito | Risposta del varco PNT-0454 |
| --- | --- |
| Nuova classe di programmi | Un chiamante con una misura locale `Intero` seguita da due risultati di fase |
| Nuova proprietà del compilatore | T0Z1 conserva legame e indici; RIG1 emette una sola somma SSA dominatrice e due usi |
| Avanzamento verso `talec` in TALE | Una routine coordinatrice può produrre e inoltrare una misura di fase nominata |

| Quesito | Risposta del varco PNT-0455 |
| --- | --- |
| Nuova classe di programmi | Un chiamante con un locale base, una misura derivata da quel locale e due risultati di fase |
| Nuova proprietà del compilatore | L'ambiente del chiamante cresce in ordine lessicale; T0Z1 conserva la dipendenza e RIG1 riusa le uniche definizioni dominatrici di base e misura |
| Avanzamento verso `talec` in TALE | Una routine coordinatrice può derivare una misura da stato locale già calcolato e inoltrarla a più fasi |

| Quesito | Risposta del varco PNT-0456 |
| --- | --- |
| Nuova classe di programmi | Una coordinatrice unaria che deriva una misura dal proprio parametro e la inoltra a due osservazioni di fase |
| Nuova proprietà del compilatore | Parametro, misura e risultati attraversano T0Z1 e RIG1 con indici distinti, dominanza esplicita e singola valutazione |
| Avanzamento verso `talec` in TALE | Una routine di compilazione può ricevere una dimensione dall'esterno, derivarne la misura di lavoro e coordinare più verifiche senza incorporare il dato |

| Quesito | Risposta del varco PNT-0457 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie con nomi effettivi per procedura, parametro, misura e risultati locali |
| Nuova proprietà del compilatore | Dichiarazioni e riferimenti strutturali sono risolti per ambito; T0Z1/RIG1 derivano nomi e dimensioni senza cambiare formato |
| Avanzamento verso `talec` in TALE | Le routine di fase possono usare nomi di dominio mantenendo lo stesso grafo tipato e la stessa chiamata d'ingresso |

| Quesito | Risposta del varco PNT-0458 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie con zero o una misura locale prima dei due risultati di fase |
| Nuova proprietà del compilatore | La cardinalità sorgente determina indici T0Z1 e quindici o sedici componenti RIG1 senza cambiare formato o ABI |
| Avanzamento verso `talec` in TALE | Una fase può consumare direttamente il parametro già disponibile oppure una misura derivata, senza duplicare la coordinatrice |

| Quesito | Risposta del varco PNT-0459 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie alimentate dall'estrazione totalizzata di un vettore compatto incorporato |
| Nuova proprietà del compilatore | Descrittore, indice e ripiego attraversano T0Z1 e diventano vettore, accesso e chiamata RIG1 senza nuovi formati |
| Avanzamento verso `talec` in TALE | Una routine coordinatrice riceve un valore derivato da dati strutturati già validati, non soltanto un letterale incorporato |

| Quesito | Risposta del varco PNT-0460 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie alimentate dal risultato di una funzione di fase applicata a dati compatti totalizzati |
| Nuova proprietà del compilatore | Due chiamate annidate T0Z1 diventano due definizioni RIG1 ordinate, dense e ricostruite integralmente |
| Avanzamento verso `talec` in TALE | L'ingresso della coordinatrice proviene da una fase dichiarata, non direttamente dal contenitore incorporato |

| Quesito | Risposta del varco PNT-0461 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie alimentate da uno dei due produttori unari dichiarati |
| Nuova proprietà del compilatore | Il nome del produttore determina lo stesso indice di procedura in T0Z1 e RIG1 |
| Avanzamento verso `talec` in TALE | La fase viene scelta per identità nominale e può trasformare il valore prima della coordinatrice |

| Quesito | Risposta del varco PNT-0462 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici unarie alimentate da una procedura di fase distinta dagli osservatori |
| Nuova proprietà del compilatore | Raccolta dichiarativa, risoluzione e indici conservano il ruolo come ottavo record T0Z1/RIG1 |
| Avanzamento verso `talec` in TALE | Uno stadio di trasformazione può avere identità e corpo propri senza essere mascherato da un osservatore |

| Quesito | Risposta del varco PNT-0463 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici alimentate da una fase distinta che restituisce due valori correlati |
| Nuova proprietà del compilatore | Costruzione, passaggio per valore e proiezione di un prodotto binario attraversano TALE, T0Z1 e RIG1 |
| Avanzamento verso `talec` in TALE | Uno stadio emette un nodo strutturato consumabile dallo stadio successivo, non soltanto uno scalare |

| Quesito | Risposta del varco PNT-0464 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici che consumano distintamente due valori correlati prodotti da una fase precedente |
| Nuova proprietà del compilatore | Due proiezioni ordinate dello stesso prodotto alimentano cammini diversi conservando tipi, indici e uso SSA attraverso T0Z1 e RIG1 |
| Avanzamento verso `talec` in TALE | Una fase può consegnare insieme stato sintattico e stato dei tipi, poi consumati separatamente senza un secondo contenitore o alias nascosti |

| Quesito | Risposta del varco PNT-0465 |
| --- | --- |
| Nuova classe di programmi | Coordinatrici che restituiscono uno fra due esiti strutturati prodotti da verifiche distinte |
| Nuova proprietà del compilatore | Il `RisultatoIntero` selezionato attraversa firma, unione, ritorno T0Z1/RIG1 e ABI composta senza scalarizzazione anticipata |
| Avanzamento verso `talec` in TALE | La diagnostica di una fase può restare strutturata fino al confine che sceglie esplicitamente il valore di ripiego |

| Quesito | Risposta del varco PNT-0466 |
| --- | --- |
| Nuova classe di programmi | Chiamanti che affidano a una procedura distinta la totalizzazione di un esito prodotto dalla coordinatrice |
| Nuova proprietà del compilatore | Il risultato composto attraversa una seconda chiamata ternaria con un esito neutro esplicito, conservando tag, carico e ordine degli argomenti |
| Avanzamento verso `talec` in TALE | Coordinamento e politica di riduzione possono essere stadi nominati distinti senza una nuova rappresentazione |

| Quesito | Risposta del varco PNT-0467 |
| --- | --- |
| Nuova classe di programmi | Chiamanti che costruiscono il carico di un esito diagnostico mediante una procedura nominata e lo inoltrano come argomento composto |
| Nuova proprietà del compilatore | Una chiamata scalare annidata nel costruttore di `RisultatoIntero` è valutata una volta e ordinata prima della totalizzazione ternaria |
| Avanzamento verso `talec` in TALE | Una fase può produrre dati diagnostici calcolati senza scalarizzarli o incorporarli come costanti nel coordinamento |

| Quesito | Risposta del varco PNT-0468 |
| --- | --- |
| Nuova classe di programmi | Totalizzatori il cui ripiego scalare finale è prodotto da una procedura nominata |
| Nuova proprietà del compilatore | Due chiamate scalari in argomenti eterogenei sono valutate una volta, ordinate e riusano canonicamente il medesimo letterale SSA |
| Avanzamento verso `talec` in TALE | La politica diagnostica può derivare sia il carico sia il ripiego terminale dai risultati di fasi nominate senza costanti incorporate nel coordinamento |

| Quesito | Risposta del varco PNT-0469 |
| --- | --- |
| Nuova classe di programmi | Totalizzatori il cui secondo esito è prodotto da un verificatore binario nominato alimentato da una fase scalare |
| Nuova proprietà del compilatore | Una chiamata strutturata annidata è risolta, tipizzata e abbassata come grafo SSA prima di essere passata senza iniezione diretta |
| Avanzamento verso `talec` in TALE | Le diagnostiche di fase attraversano due confini nominali distinti prima della totalizzazione |

| Quesito | Risposta del varco PNT-0470 |
| --- | --- |
| Nuova classe di programmi | Totalizzatori il cui ripiego scalare deriva da un esito strutturato verificato e da un recupero esplicito |
| Nuova proprietà del compilatore | Una chiamata binaria annidata che restituisce `RisultatoIntero` viene abbassata in salto su somma, due bracci e unione parametrica prima del consumatore |
| Avanzamento verso `talec` in TALE | Le diagnosi restano tipate fino al confine di politica che richiede uno scalare |

| Quesito | Risposta del varco PNT-0471 |
| --- | --- |
| Nuova classe di programmi | Chiamanti che nominano e conservano un esito verificato prima di applicare la politica di ripiego |
| Nuova proprietà del compilatore | Il legame e il riferimento `RisultatoIntero` attraversano T0Z1 e diventano una singola definizione riusata nel grafo SSA |
| Avanzamento verso `talec` in TALE | Produzione diagnostica e scalarizzazione possono essere passi espliciti distinti nello stesso stadio sorgente |

| Quesito | Risposta del varco PNT-0472 |
| --- | --- |
| Nuova classe di programmi | Chiamanti che inoltrano un esito strutturato locale e ne ricavano anche una politica scalare |
| Nuova proprietà del compilatore | Due riferimenti T0Z1 allo stesso locale diventano un'unica definizione SSA riusata in una chiamata e in un controllo a blocchi |
| Avanzamento verso `talec` in TALE | Una diagnostica di fase può essere trasportata e ispezionata senza ricomputazione nello stesso coordinatore |

| Quesito | Risposta del varco PNT-0473 |
| --- | --- |
| Nuova classe di programmi | Chiamanti che fanno attraversare a un esito strutturato locale una procedura intermedia tipata prima del consumo |
| Nuova proprietà del compilatore | Parametro e ritorno `RisultatoIntero` di una procedura identità sono risolti e abbassati conservando l'unica produzione SSA del chiamante |
| Avanzamento verso `talec` in TALE | Le diagnostiche possono attraversare fasi nominali intermedie senza ricostruzione né scalarizzazione anticipata |

| Quesito | Risposta del varco PNT-0474 |
| --- | --- |
| Nuova classe di programmi | Chiamanti che conservano due risultati locali distinti e li affidano a consumatori strutturali differenti |
| Nuova proprietà del compilatore | Due legami `RisultatoIntero` annidati mantengono indici, produttori e valori SSA separati attraverso inoltro e recupero |
| Avanzamento verso `talec` in TALE | Più diagnostiche di fase possono convivere nello stesso stadio prima della politica finale |

| Quesito | Risposta del varco PNT-0475 |
| --- | --- |
| Nuova classe di programmi | Politiche finali che ricevono tre risultati strutturati provenienti da fase, inoltro e locale |
| Nuova proprietà del compilatore | Tipo, ordine e identità di tre somme sono conservati fino ai recuperi annidati del consumatore |
| Avanzamento verso `talec` in TALE | Le diagnostiche attraversano l'intero stadio senza scalarizzazione anticipata e convergono in una sola politica esplicita |

| Quesito | Risposta del varco PNT-0476 |
| --- | --- |
| Nuova classe di programmi | Il comando pubblico accetta due produttori di risultati e una politica che riceve insieme entrambi i valori composti |
| Nuova proprietà del compilatore | Un secondo candidato Seed seleziona la grammatica PNT-0407 e conserva variante, contenuto, identità e ordine attraverso la RIG1 comune |
| Avanzamento verso `talec` in TALE | Un'altra classe composta raggiunge il comando reale senza analisi semantica nel coordinatore ospitante e senza ampliare la macchina Seed |

| Quesito | Risposta del varco PNT-0477 |
| --- | --- |
| Nuova classe di programmi | Il comando pubblico accetta due produttori di risultati, una politica ternaria e un ripiego scalare calcolato dal chiamante |
| Nuova proprietà del compilatore | Il candidato Seed PNT-0408 conserva ordine e identità dei due risultati e il quinto argomento ABI `X4` attraverso l'abbassamento RIG1 comune |
| Avanzamento verso `talec` in TALE | Una politica di recupero configurabile raggiunge il comando reale senza semantica ospitante, nuovo formato o ampliamento della macchina Seed |

| Quesito | Risposta del varco PNT-0478 |
| --- | --- |
| Nuova classe di programmi | Il comando pubblico accetta due verificatori unari che producono risultati composti dipendenti dai rispettivi ingressi e un ripiego scalare |
| Nuova proprietà del compilatore | Parametri dominanti, unioni tipate, destinazioni delle chiamate e quinto argomento ABI restano distinti attraverso il dispatcher comune |
| Avanzamento verso `talec` in TALE | Fasi diagnostiche configurate da ingressi reali raggiungono il compilatore invocabile senza semantica nel coordinatore ospitante |

| Quesito | Risposta del varco PNT-0479 |
| --- | --- |
| Nuova classe di programmi | Il comando pubblico accetta due verificatori binari che confrontano coppie atteso/osservato e producono risultati composti con ripiego scalare |
| Nuova proprietà del compilatore | Ordine dei parametri, confronto `%1`/`%0`, contenuto d'errore `%1`, unioni e destinazioni restano distinti attraverso il dispatcher comune |
| Avanzamento verso `talec` in TALE | Riferimento e misura delle verifiche di fase raggiungono separatamente il compilatore invocabile senza semantica nel coordinatore ospitante |
