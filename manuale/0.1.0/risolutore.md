<!-- SPDX-License-Identifier: Apache-2.0 -->

# Secondo traguardo di autonomia: riscrivere Z3 in TALE

Dopo [l’autocompilazione](autocompilazione.md) il secondo traguardo è
**riscrivere in TALE il risolutore oggi fornito da Z3**. Il compilatore e
il risolutore dovranno potersi ricostruire insieme dai sorgenti su macOS.
Oggi [il verificatore](../../tale/dimostra.py) avvia il programma esterno
`z3` e si fida del suo giudizio.

Il lavoro ha due criteri di arrivo distinti. L’autonomia di TALE si raggiunge
quando un Mac senza Z3 riesce a ricostruire e verificare l’intera catena,
compilatore e risolutore compresi. La compatibilità generale con Z3 richiede
inoltre una versione di riferimento fissata, un inventario delle capacità e
prove per ogni famiglia dichiarata. Un primo risolutore aritmetico copre solo
una parte del secondo obiettivo.

## La prima domanda che deve risolvere

Il [quadrato](../../esempi/quadrato.tale) accetta lati interi da 0 a 3 037 000 499.
C’è un lato ammesso il cui quadrato supera 2⁶³ − 1? Il [nucleo Python](../../tale/nucleo.py)
ricontrolla la [prova per tutto il dominio](prove.md#quanto-può-valere-il-quadrato)
con l’aritmetica esatta degli interi, senza avviare Z3.

```sh
python3 -B -m tale.nucleo esempi/quadrato.tale esempi/quadrato.prova
```

Ora alza di uno il limite in una copia privata e controlla il nuovo estremo.

```sh
(
    cartella=$(mktemp -d) || exit 1
    trap 'rm -f "$cartella/copia.tale" && rmdir "$cartella"' EXIT
    sed 's/3037000499/3037000500/' esempi/quadrato.tale > "$cartella/copia.tale"
    python3 -B -m tale.nucleo "$cartella/copia.tale" --controesempio 3037000500
)
```

Per questo solo ingresso il nucleo controlla la precondizione e ricostruisce
il primo calcolo del corpo che supera i limiti. Il prodotto matematico vale
9 223 372 037 000 250 000, oltre il massimo 9 223 372 036 854 775 807.
Il dato basta a smentire la sicurezza del programma modificato. La ricerca
di altri ingressi resta un compito del risolutore.

Per `--controesempio` passa gli interi decimali nell’ordine dei parametri.
Nel caso aritmetico il nucleo ammette una funzione scalare autonoma.
I requisiti confrontano ciascun parametro con costanti intere e si uniscono
con `e`. Il corpo usa somme, differenze e prodotti. Il nucleo controlla
ogni operazione prima di usare
il risultato, anche se una sottrazione successiva lo riporterebbe nei limiti.
Un ingresso escluso dal contratto o un calcolo che resta nei limiti viene
respinto come controesempio.

La [regola del quadrato](prove.md#quando-posso-usare-la-regola-del-quadrato)
permette anche di dimostrare la non negatività quando il dominio attraversa
lo zero. Il nucleo ricontrolla che i fattori siano lo stesso polinomio.

### Come si cerca un controesempio per massimo?

Per [massimo](../../esempi/massimo.tale) il comando seguente costruisce un
certificato [`ordine 1`](prove.md#le-regole-di-ordine-1) e lo scrive
sull’uscita ordinaria dopo il controllo del nucleo.

```sh
python3 -B -m tale.nucleo esempi/massimo.tale --genera-ordine
```

La ricerca copre solo il profilo `ordine 1`. La guardia confronta due
parametri e ciascun ramo restituisce uno dei due. Sostituendo il parametro
scelto a `risultato`, anche le garanzie confrontano soltanto nomi. L’ordine
fra gli ingressi determina quindi il ramo e la verità di ogni confronto.
Bastano tre casi disgiunti per coprire tutte le coppie di interi a 64 bit
con segno. Il risolutore prova nell’ordine `1 0` per `primo > secondo`,
`0 1` per `primo < secondo` e `0 0` per `primo == secondo`.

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

Il primo comando Python termina con codice 1 e lascia vuota l’uscita ordinaria.
Sull’uscita diagnostica indica `primo = 1, secondo = 0` e la prima garanzia
violata alla riga 2. Il ramo falso restituisce 0, che è minore di 1. Il secondo comando
ricontrolla soltanto la coppia fornita e termina con codice 0 perché ha
confermato la violazione.

## Interfaccia che ci serve oggi

Per i contratti il traduttore genera formule SMT-LIB senza quantificatori,
nella logica `QF_NIA`. Il primo parametro corrisponde a `dato`, il secondo,
se presente, a `dato2`. Ciascun parametro è vincolato a 64 bit con segno.
I termini intermedi usano interi matematici. Interpretare ogni moltiplicazione
con il troncamento della macchina cambierebbe la domanda sul traboccamento.

Per riprodurre le due famiglie di domande oggi necessarie, esegui

```sh
mkdir -p build
./talec esempi/area.tale --obblighi build/area.smt2
./talec esempi/area.tale --piano > build/area-piano.smt2
z3 -smt2 build/area.smt2
z3 -smt2 build/area-piano.smt2
```

Il primo file produce nove risposte `unsat`. Cerca, fra l’altro, una misura
ammessa per cui la chiamata infrange la precondizione di `quadrato`. Ogni
chiamata ha un simbolo `esito…` distinto. Sul percorso che la esegue,
il simbolo rappresenta un intero con segno a 64 bit conforme alle garanzie
della funzione chiamata. Al cambio di funzione `(reset)` elimina anche
le dichiarazioni precedenti.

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
vale per l’intero nucleo di avvio, per ciascuna domanda e per la chiusura
nella sessione di una funzione nativa isolata, oppure per ogni invocazione
separata. Quando cerca un testimone e riceve `sat`, il compilatore ripete
la domanda con `get-value` per ottenere i parametri nell’ordine della firma.
Controlla forma e intervallo dei valori ricevuti. Per il testimone del
dominio produce un’ulteriore domanda con gli ingressi fissati.
Una risposta `unknown`, un esempio illeggibile o la scadenza del tempo
impediscono la pubblicazione. Le [prove della convenzione privata](../../prove/test_registri.py)
controllano anche il rifiuto di risposte vuote o contraddittorie.

**Tre esiti logici.** Se la domanda ha una soluzione, ricontrollare il
testimone sulla formula originale. Se è impossibile, ricontrollare la
derivazione da premesse autorizzate. Se resta aperta, preservare la
destinazione precedente e spiegare l’ostacolo. Una concordanza fra due
risolutori serve a trovare scarti. L’autorità per accettare una dimostrazione
spetta al nucleo indipendente. Anche i casi ritenuti ovvi seguono la regola.

## Percorso di riscrittura

1. **Rileggere.** Riutilizzare il lettore di numeri dell’avviamento e
   rappresentare termini condivisi, tipi e ambienti. Dare al verificatore
   due domande consecutive. La seconda perde le ipotesi locali della prima.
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
5. **Estendere.** Registrare per versione i formati, i comandi e le teorie
   compatibili. Estendere la copertura degli interi e delle parole di bit,
   poi introdurre gli array, le funzioni non interpretate, i tipi di dati,
   i reali, i quantificatori
   e le procedure di ottimizzazione secondo i programmi che ne hanno bisogno.
   Documentare per ciascuna teoria le combinazioni sostenute e i casi aperti.

Prima di applicare i requisiti ci sono 2⁶⁴ valori per un parametro e
2¹²⁸ coppie per due parametri. Esaminarli in sequenza sarebbe impraticabile. Le decisioni sul dominio vanno sfruttate
anche per ridurre il costo della ricerca. Nel caso generale l’aritmetica
intera non lineare è indecidibile. Un tempo limite protegge il ciclo di lavoro
e comporta un esito inconcluso.

## Prova di indipendenza su macOS

Su una macchina pulita conserva solo gli strumenti dichiarati per l’avvio.
Escludi installazioni e copie incorporate di Z3, interfacce Python, processi
remoti e risposte precalcolate. Controlla la provenienza delle dipendenze
e le librerie caricate, compresi i processi figli. Costruisci il primo
controllore con regole elementari ricontrollabili anche durante l’avvio.
Il risolutore può così essere verificato prima di essere usato per costruire
la generazione che lo contiene.

Ricostruisci compilatore e risolutore, ripeti il confronto di due generazioni,
verifica le prove da zero e compila una funzione nuova e una variante falsa.
Conserva i comandi, le impronte, il tempo e il primo scarto riproducibile.
Il collaudo comprende un controesempio alterato, una prova mutilata, un’ipotesi
scaduta e una risposta inconclusa. Ogni caso deve fermare la pubblicazione.
Solo allora il secondo traguardo è raggiunto per il profilo dichiarato.

## Fonti per la compatibilità

La [specifica SMT-LIB](https://smt-lib.org/language.shtml) definisce lo
scambio, mentre il [catalogo delle logiche](https://smt-lib.org/logics-all.shtml)
distingue i frammenti. La [guida degli autori di Z3](https://theory.stanford.edu/~nikolaj/programmingz3.html)
descrive modelli, prove, interrogazioni successive e teorie. Per un eventuale
riuso di sorgenti controllare la [licenza del componente](https://github.com/Z3Prover/z3/blob/master/LICENSE.txt)
e conservare gli avvisi applicabili. La reimplementazione di TALE usa nomi e
diagnosi in italiano. Le parole del formato di scambio restano quelle standard.
