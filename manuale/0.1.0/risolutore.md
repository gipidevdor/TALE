<!-- SPDX-License-Identifier: Apache-2.0 -->

# Secondo traguardo di autonomia: riscrivere Z3 in TALE

Oggi il [verificatore](../../tale/dimostra.py) avvia il programma esterno
`z3` e si fida del suo giudizio. Dopo [l’autocompilazione](autocompilazione.md)
il secondo traguardo è **riscrivere in TALE il risolutore oggi fornito da Z3**.
Su macOS dovremo poter ricostruire insieme il compilatore e il risolutore
a partire dai rispettivi sorgenti.

Per stabilire a che punto siamo, distinguiamo due risultati.

- **Autonomia di TALE.** Un Mac privo di Z3 deve poter ricostruire e verificare
  l’intera catena, compresi il compilatore e il risolutore.
- **Compatibilità generale con Z3.** Occorre fissare una versione di riferimento,
  elencarne le funzionalità e preparare prove per ogni famiglia dichiarata.
  Un primo risolutore aritmetico copre soltanto una parte di questo lavoro.

## La prima domanda che deve risolvere

Il programma [quadrato](../../esempi/quadrato.tale) accetta lati interi da 0
a 3 037 000 499. Esiste un lato ammesso il cui quadrato supera 2⁶³ − 1?
Segui la [verifica del quadrato su tutto il dominio](prove.md#quanto-può-valere-il-quadrato).
Il [nucleo Python](../../tale/nucleo.py) controlla la prova con aritmetica
esatta senza avviare Z3. Per il limite dichiarato la risposta è negativa.

Ora alza di uno il limite in una copia privata e controlla il nuovo estremo.

```sh
(
    cartella=$(mktemp -d) || exit 1
    trap 'rm -f "$cartella/copia.tale" && rmdir "$cartella"' EXIT
    sed 's/3037000499/3037000500/' esempi/quadrato.tale > "$cartella/copia.tale"
    python3 -B -m tale.nucleo "$cartella/copia.tale" --controesempio 3037000500
)
```

Il nucleo verifica che il nuovo estremo sia ammesso dal requisito. Poi segue
il corpo fino alla prima operazione che supera i limiti. In questo caso il
prodotto matematico vale 9 223 372 037 000 250 000. Il massimo rappresentabile
è 9 223 372 036 854 775 807. Questo singolo ingresso smentisce la sicurezza
del programma modificato. La ricerca di altri ingressi spetta al risolutore.

Con `--controesempio` passa gli interi decimali nell’ordine dei parametri.
Per il profilo aritmetico scegli una funzione scalare autonoma. Il nucleo
ricava un intervallo per parametro da confronti diretti con costanti intere
uniti con `e`. Il corpo usa somme, differenze e prodotti. Un vincolo fra
parametri come `letti <= lunghezza` richiede un altro metodo. Il profilo
[`intervalli 1`](prove.md#controllare-le-inclusioni-senza-z3) può controllare
la derivazione di `restanti` su tutte le coppie ammesse.

Una sottrazione può riportare un risultato entro i limiti dopo un prodotto
troppo grande. Per questo il nucleo controlla [ogni operazione eseguita](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Per smentire la sicurezza aritmetica basta un ingresso ammesso che porti
almeno un risultato intermedio o finale fuori dai 64 bit con segno.

Per provare il confine, lancia il controllo sul più grande ingresso ammesso
dalla funzione originale.

```sh
python3 -B -m tale.nucleo esempi/quadrato.tale --controesempio 3037000499
```

Il nucleo termina con codice 1 perché quel quadrato rientra nei 64 bit con segno.
Per `massimo` cambia la proprietà da smentire. Anche se tutti i valori
rientrano nei limiti, il risultato può violare una garanzia.

Se il dominio attraversa lo zero, usa la
[regola del quadrato](prove.md#quando-posso-usare-la-regola-del-quadrato)
per dimostrare che il prodotto è non negativo. Il nucleo verifica che i due
fattori rappresentino lo stesso polinomio.

### Come si cerca un controesempio per massimo?

Per [massimo](../../esempi/massimo.tale) il comando seguente costruisce un
certificato [`ordine 1`](prove.md#le-regole-di-ordine-1) e lo scrive
sull’uscita ordinaria dopo il controllo del nucleo.

```sh
python3 -B -m tale.nucleo esempi/massimo.tale --genera-ordine
```

Per cercare un controesempio, sostituisci nelle garanzie `risultato` con
il parametro restituito dal ramo. Con il profilo `ordine 1` restano soltanto
confronti fra nomi. L’ordine dei due ingressi determina quindi sia il ramo
eseguito sia la validità di ciascuna garanzia.

Tutte le coppie di interi con segno a 64 bit ricadono in tre casi disgiunti.
Il risolutore esamina un rappresentante per caso. La completezza su queste tre coppie dipende dalla stabilità di ogni
confronto al variare dei valori entro un caso. Per esempio, sostituire
`primo >= secondo` con `primo >= 0` romperebbe questa proprietà.
Sulle coppie $(1,0)$ e $(-1,-2)$ il primo intero supera il secondo.
Il nuovo confronto cambia tuttavia da vero a falso. Il profilo rifiuta
quel tipo di confronto prima di iniziare la ricerca.

Prova prima `1 0` per
`primo > secondo`, poi `0 1` per `primo < secondo` e infine `0 0` per
`primo == secondo`.

Inverti la guardia in una copia privata e ripeti la ricerca.

```sh
(
    cartella=$(mktemp -d) || exit 1
    trap 'rm -f "$cartella/copia.tale" && rmdir "$cartella"' EXIT
    sed 's/se primo > secondo/se primo < secondo/' esempi/massimo.tale > "$cartella/copia.tale"
    python3 -B -m tale.nucleo "$cartella/copia.tale" --genera-ordine
    python3 -B -m tale.nucleo "$cartella/copia.tale" --controesempio 1 0
)
```

Il primo comando Python cerca una derivazione valida. Termina con codice 1 e
lascia vuota l’uscita ordinaria. Sul flusso di errore indica
`primo = 1, secondo = 0` e la prima garanzia violata alla riga 2.
Il ramo falso restituisce 0, che è minore di 1.

Il secondo comando verifica se proprio la coppia fornita smentisce la
garanzia. Termina con codice 0 perché il nucleo conferma la violazione.

## Interfaccia che ci serve oggi

Nel profilo scalare ordinario il [traduttore](../../tale/dimostra.py)
genera formule SMT-LIB prive di quantificatori nella logica `QF_NIA`.
Per esempio, negli obblighi di `area` il risultato di `quadrato` è un
intero vincolato dal contratto. Per le proiezioni di
[risultati composti](obblighi.md) da funzioni private già verificate e
senza calcoli sospesi può servire `QF_UFNIA`, che aggiunge simboli di
funzione. Il cambio di logica richiede di conservare l’uguaglianza dei risultati delle funzioni
pure su argomenti uguali. Per esempio, da $x=y$ e dalla dichiarazione del
simbolo $f$ deduci $f(x)=f(y)$ anche quando la formula non definisce il corpo
di $f$. Per modellare una lettura che può cambiare occorre esprimere anche
lo stato da cui dipende.

Nel caso di `area` il primo parametro prende il nome `dato`. Per una
[funzione con due parametri](../../esempi/massimo.tale) il secondo prende
il nome `dato2`. Negli esempi eseguibili di questo capitolo i parametri scalari interi
appartengono al dominio con segno a 64 bit. I termini intermedi usano gli interi matematici.

Considera ancora il lato 3 037 000 500. Il verificatore deve stabilire se
il prodotto matematico supera il massimo. Troncare il prodotto a 64 bit
prima del confronto eliminerebbe proprio l’informazione che serve per
riconoscere il superamento.

Per riprodurre le due famiglie di domande oggi necessarie, esegui

```sh
mkdir -p build
./talec esempi/area.tale --obblighi build/area.smt2
./talec esempi/area.tale --piano > build/area-piano.smt2
z3 -smt2 build/area.smt2
z3 -smt2 build/area-piano.smt2
```

Il primo file produce nove risposte `unsat`. Una delle nove domande cerca
una misura ammessa da `area` che violi il requisito di `quadrato`.
Ogni chiamata introduce un simbolo `esito…` distinto. Sul percorso che
esegue la chiamata questo simbolo rappresenta un intero con segno a 64 bit
che soddisfa le garanzie della funzione chiamata. Al passaggio alla funzione
successiva il comando `(reset)` elimina anche le dichiarazioni precedenti.

Il secondo file produce un solo `unsat`. La [convenzione privata](../../tale/registri.py)
usa la logica `QF_BV` per descrivere come si salvano due registri da 64 bit in
una cella da 128 bit e come si recuperano al ritorno. Anche le
[scelte dirette](../../tale/macchina.py) richiedono operazioni su parole di bit.
Questa parte serve già per ripetere il piano di [massimo](../../esempi/massimo.tale).

| Necessità | Operazioni da coprire per prime |
| --- | --- |
| Espressioni | Costanti, definizioni tipate, somma, differenza, negazione, prodotto, confronti, valori logici e scelta condizionale |
| Macchina | Estrazione e concatenazione di bit, operazioni su parole, confronti con e senza segno e scelte condizionali |
| Contesto | Dichiarazione e definizione, aggiunta di un’ipotesi, apertura e chiusura di un ambito, interrogazioni successive |
| Dominio e diagnosi | Trovare valori congiunti per tutti gli ingressi, controllarli per sostituzione, segnalare l’obbligo e la riga |
| Prova | Giustificare l’assenza di soluzioni con una derivazione esaminabile dal [nucleo](prove.md) |
| Limiti | Rispondere in modo distinto per formula non supportata, verifica inconclusa, risorse esaurite o ingresso malformato |

Il [limite di cinque secondi](obblighi.md#quando-due-controlli-possono-condividere-una-risposta)
si applica all’intero nucleo di avvio. Per una funzione nativa isolata con
una sessione aperta, ogni domanda ha un limite proprio di cinque secondi.
Anche la chiusura del processo ha un limite di cinque secondi. Se il
compilatore avvia processi separati,
il limite vale per ciascuna invocazione.

Quando cerca un testimone e riceve `sat`, il compilatore ripete la domanda
aggiungendo `get-value`. Legge i parametri nell’ordine della firma e controlla
il formato e l’intervallo dei valori ricevuti. Per confermare un testimone
del dominio pone un’altra domanda, questa volta con gli ingressi fissati.

Una risposta `unknown`, un esempio illeggibile o la scadenza del tempo
impediscono la pubblicazione. Le [prove della convenzione privata](../../prove/test_registri.py)
controllano anche che il compilatore rifiuti risposte vuote o contraddittorie.

**Criterio per il futuro risolutore.** Il nucleo indipendente dovrà decidere
se le giustificazioni bastano per accettare una dimostrazione. La ricerca
potrà dare tre esiti.

- Se la domanda ammette una soluzione, il nucleo ricontrollerà il testimone
  sulla formula originale.
- Se la domanda è impossibile da soddisfare, il nucleo ricontrollerà la
  derivazione a partire dalle premesse autorizzate.
- Se la domanda resta aperta, il compilatore conserverà il file precedente
  e spiegherà che cosa ha impedito di concludere.

Confrontare le risposte di due risolutori aiuterà a localizzare le differenze.
Tutte le prove, comprese quelle dei casi più semplici, passeranno comunque
dal nucleo indipendente.

## Percorso di riscrittura

1. **Rileggere.** Riutilizzare il lettore di numeri dell’avviamento e
   rappresentare termini condivisi, tipi e ambienti. Dare al verificatore
   due domande consecutive separate da `reset`. La seconda deve essere libera
   dalle ipotesi locali della prima.
2. **Ricontrollare.** Scrivere in TALE un calcolatore esatto su interi di
   ampiezza variabile e un controllore delle prime derivazioni. Alterare una
   cifra, un segno o una premessa deve invalidare il passo interessato.
3. **Cercare.** Aggiungere normalizzazione, propagazione di intervalli,
   separazione dei casi e ragionamento proposizionale con apprendimento
   delle clausole. Ogni semplificazione conserva la relazione con la formula
   d’origine. La ricerca suggerisce un percorso che il controllore rilegge.
4. **Sostituire.** Far risolvere al programma nativo tutti gli obblighi della
   libreria, del compilatore e del risolutore stesso. Mantenere il confronto
   esterno soltanto nelle prove di sviluppo. Qualunque dipendenza transitoria
   rimasta va dichiarata prima di attribuire l’autonomia alla catena.
5. **Estendere.** Registrare per ogni versione i formati, i comandi e le teorie
   compatibili. Ampliare la copertura degli interi e delle parole di bit.
   Quando i programmi lo richiedono, introdurre gli array, le funzioni non
   interpretate, i tipi di dati, i reali, i quantificatori e le procedure di
   ottimizzazione. Documentare per ciascuna teoria le combinazioni supportate
   e i casi aperti.

Prima di applicare i requisiti ci sono 2⁶⁴ valori possibili per un parametro
e 2¹²⁸ coppie per due parametri. Anche se l’insieme è finito, esaminarli tutti
in sequenza sarebbe impraticabile. Conviene usare i limiti del dominio per
restringere la ricerca, come nella prova di `quadrato`.

Nel caso generale, con interi senza limiti, l’aritmetica intera non lineare
è indecidibile. Una scadenza pone un limite al tempo di attesa. Se a quel
punto la ricerca è ancora aperta, l’esito resta inconcluso.

## Prova di indipendenza su macOS

Per collaudare l’autonomia su una macchina pulita conserva soltanto gli
strumenti dichiarati per l’avvio. Escludi installazioni e copie incorporate
di Z3, interfacce Python, processi remoti e risposte precalcolate. Controlla
l’origine delle dipendenze e le librerie caricate anche dai processi figli.

Il primo controllore deve usare regole elementari che puoi ricontrollare
durante l’avvio. Con quel controllore verifica il risolutore prima di usarlo
per costruire la generazione che lo conterrà.

Ricostruisci compilatore e risolutore, confronta di nuovo due generazioni,
verifica le prove da zero e compila una funzione nuova. Cambia il corpo in
modo da violare la garanzia e controlla che la compilazione si fermi.
Conserva i comandi, le impronte, il tempo e il primo scarto riproducibile.

Completa il collaudo con un controesempio alterato, una prova mutilata,
un’ipotesi uscita dal suo ambito e una risposta inconclusa. Ogni caso deve
impedire la pubblicazione. Il superamento di tutti i controlli stabilisce
l’autonomia per il profilo dichiarato.

## Fonti per la compatibilità

La [specifica SMT-LIB](https://smt-lib.org/language.shtml) definisce lo
scambio, mentre il [catalogo delle logiche](https://smt-lib.org/logics-all.shtml)
distingue i frammenti. La [guida degli autori di Z3](https://theory.stanford.edu/~nikolaj/programmingz3.html)
descrive modelli, prove, interrogazioni successive e teorie. Se riusi dei
sorgenti, controlla la [licenza del componente](https://github.com/Z3Prover/z3/blob/master/LICENSE.txt)
e conserva gli avvisi applicabili. La reimplementazione di TALE usa nomi e
diagnosi in italiano. Le parole del formato di scambio restano quelle standard.
