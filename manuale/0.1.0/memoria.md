<!-- SPDX-License-Identifier: Apache-2.0 -->

# Memoria locale e prestiti

Per calcolare il negativo di un’immagine, ogni tono da 0 a 255 diventa
`255 - tono`. Proviamo a tenere l’originale e il negativo in due zone
dello stesso blocco. Il compilatore deve stabilire quali byte puoi usare
in ogni punto del calcolo.

## Riservare, scrivere e leggere

Nel programma eseguibile il parametro e il risultato occupano ciascuno
una [parola da 64 bit](specifica.md#valori-e-rappresentazioni-nella-0-1-0). I dati locali
occupano invece otto byte, che puoi inizializzare separatamente.

Salva in `negativo.tale`. I nomi `ingresso` e `uscita` indicano due
porzioni dello spazio riservato. L’ultima espressione restituisce un intero.

```tale
pubblica funzione negativo(tono: Intero) restituisce Intero
    richiede { 0 <= tono e tono <= 255 }
    garantisce { risultato == 255 - tono }
{
    sia dati = spazio(8)
    scrivi dati[0] = tono
    sia blocco = sposta dati
    sia ingresso = osserva blocco[0, 4]
    sia uscita = modifica blocco[4, 8]
    scrivi uscita[0] = 255 - ingresso[0]
    se tono == 0 {
        scrivi blocco[4] = 255
        blocco[4]
    } altrimenti {
        uscita[0]
    }
}
```

```sh
./talec negativo.tale --verifica
printf '0\n17\n255\n' | ./talec negativo.tale
```

Ottieni 255, 238 e 0. Gli estremi scambiano il nero col bianco. Con 17 puoi distinguere una lettura dell’originale
da quella del negativo.

`spazio(8)` riserva otto byte locali numerati da 0 a 7. La capienza
richiede un numero o una costante intera da 1 a 4096. All’inizio ogni
byte attende una scrittura. Subito dopo la prima scrittura di `negativo`
sostituisci `sia blocco = sposta dati` con due righe.

```tale frammento
scrivi dati[0] = dati[1]
sia blocco = sposta dati
```

Il compilatore indica che il byte 1 di `dati` non è inizializzato.
Una scrittura inizializza soltanto il byte indicato. Per riprendere l’esempio
togli la prima delle due righe.

Scrivi `scrivi nome[indice] = espressione` su una riga e vai a capo.
Le letture e le [chiamate con viste](viste.md#seguire-la-durata-attraverso-una-chiamata)
sul lato destro avvengono prima della scrittura. Il verificatore deve provare
che ogni scrittura produce un intero tra 0 e 255, anche se la scrittura
successiva lo sostituisce senza averlo letto. Alza il massimo del requisito
a 256 per vedere quale ingresso rende impossibile la prima scrittura.

### Che cosa conta la capienza

**Estensione proposta per R1.** Confronta `spazio(1)` con
`spazio[Byte](1)`. Il primo conta byte. Il secondo riserva una posizione
per un elemento della [tipologia](tipologia.md) `Byte`. Il numero di byte
fisici dipende dalla rappresentazione scelta per la destinazione.

```text
sia dati = spazio[Byte](1)
scrivi dati[0] = Byte { valore: 42 }
dati[0]
```

La prima riga riserva un posto per un elemento della tipologia `Byte`.
La seconda costruisce l’elemento e inizializza la posizione. La terza legge
un `Byte`. Se ometti la scrittura manca l’inizializzazione. Se scrivi 256
fallisce la costruzione del dato. Se leggi `dati[1]` violi il limite.
Le tre verifiche riguardano rispettivamente lo stato, il contratto della
tipologia e la capacità del blocco. Un legame come `sia b = dati[0]`
denomina il valore letto e lascia al compilatore la scelta di dove tenerlo.

Per `spazio[T](n)` occorre una rappresentazione memorizzabile di `T` con
dimensione e allineamento definiti. Anche quando si conoscono entrambi,
riservare un posto non fornisce alcun testimone per il tipo. Con `Vuoto`
manca ogni possibile dato iniziale. Il [diritto di accesso](permessi.md)
e la validità dell’elemento rimangono obblighi distinti.

## Copiare un valore o trasferire la proprietà

`sia copia = dati[0]` conserva il valore visibile in quel momento.
Puoi riscrivere il byte senza alterare la copia. Con `sia blocco = sposta dati`
trasferisci invece l’intero spazio con le inizializzazioni già eseguite.
`blocco` diventa il solo proprietario. Usare ancora `dati` fa indicare
al compilatore il punto del trasferimento.

Solo il proprietario può trasferire uno spazio e solo dopo l’ultimo uso
dei prestiti ancora necessari. A fine ambito il rilascio è automatico
in ordine inverso rispetto alle dichiarazioni. Un blocco creato dentro
un ramo può produrre un intero da usare fuori dal ramo. Un nome che
indica i suoi byte scade alla chiusura del ramo.

## Dividere uno spazio

Un intervallo `[inizio, fine]` nel sorgente comprende l’inizio ed esclude
la fine. Scrivendo `osserva blocco` o `modifica blocco` senza estremi
prendi in prestito tutta l’origine. Il primo indice della vista vale sempre
zero. Nell’esempio `uscita[0]` e `blocco[4]` indicano lo stesso byte.

| Operazione | Permessi finché la vista serve |
| --- | --- |
| `osserva blocco[0, 4]` | Puoi leggere i byte da 0 a 3 anche attraverso altre viste di lettura. |
| `modifica blocco[4, 8]` | Puoi leggere e scrivere i byte da 4 a 7 attraverso la vista esclusiva. |
| `osserva uscita[1, 3]` | I byte 5 e 6 diventano di sola lettura. La vista madre può ancora scrivere i byte 4 e 7. |

Una vista di lettura impedisce le scritture sui byte che copre. Una vista
modificabile esclude anche le letture indipendenti sugli stessi byte.
Puoi derivare altre viste rispettando il permesso di origine. Le viste
derivate sospendono gli accessi incompatibili della madre sulla porzione
presa in prestito. Intervalli adiacenti possono coesistere. Basta un solo
byte comune per generare un conflitto fra due scrittori nello stesso blocco.

## Individuare l’ultimo uso

La scrittura prima del bivio usa `uscita[0]`. Quando puoi riprendere lo stesso
byte attraverso il proprietario? Cerca l’ultima operazione che usa `uscita`
in ciascun ramo. Se passi la vista a una funzione, segui anche
[le letture dopo la chiamata](viste.md#seguire-la-durata-attraverso-una-chiamata).

- Con `tono` uguale a 0 la scrittura precedente al bivio è già l’ultimo uso.
  Il proprietario può scrivere 255 in `blocco[4]` e rileggerlo.

- Con `tono` uguale a 17 la lettura finale di `uscita[0]` richiede ancora
  il prestito. Il risultato è 238.

Cambia solo l’ultima lettura del primo ramo da `blocco[4]` a `uscita[0]`.
Il valore sarebbe ancora 255. Per effettuare quella lettura, però, la vista
esclusiva deve rimanere attiva durante la scrittura in `blocco[4]`.
Il proprietario tenta così di scrivere su un byte ancora in prestito.

Nella diagnosi cerca tre punti del sorgente. Dove nasce `uscita`?
Dove tenta di scrivere il proprietario? Quale lettura tiene attivo il
prestito fino a quel punto? Per correggere il programma usa lo stesso
permesso per scrivere e leggere, oppure anticipa l’ultima lettura e
conservane una copia.

Per ricostruire il conflitto byte per byte consulta i
[permessi associati a ciascun nome](permessi.md#quali-diritti-ha-un-nome).
Per capire come Z3 controlla i percorsi segui la
[prova di inizializzazione e rilascio](permessi.md#quali-proprietà-dimostra-z3).

## Controllare i percorsi

Usa gli spazi locali nelle funzioni scalari. Un byte deve essere inizializzato
su ogni percorso che conduce alla sua lettura. Qui il primo ramo di `se`
conserva una copia del byte prima di azzerarlo.

```tale
pubblica funzione acceso(x: Intero) restituisce Intero
    garantisce { risultato == se x > 0 { 1 } altrimenti { 0 } }
{
    sia dati = spazio(1)
    se x > 0 {
        scrivi dati[0] = 1
        sia copia = dati[0]
        scrivi dati[0] = 0
        copia
    } altrimenti {
        scrivi dati[0] = 0
        dati[0]
    }
}
```

Per 1 ottieni 1 anche se il byte finale vale 0. Togli la scrittura nel ramo
`altrimenti` e la lettura fallisce per mancata inizializzazione. Anche un ramo
escluso dal contratto partecipa al controllo dei permessi. Per dimostrare il valore
scritto contano invece le condizioni che conducono alla scrittura.

Le scelte e il corto circuito degli operatori logici consumano parte dei
64 percorsi locali disponibili. Anche gli [indici variabili](viste.md)
contribuiscono al conteggio. Per passare una porzione a un’altra funzione
usa una [vista nella firma](viste.md).

## Scegliere quando trasferire il blocco

Hai due percorsi. A zero vuoi consegnare il blocco a un altro proprietario.
Negli altri casi vuoi conservare la vista di sola lettura. Dichiara una sola
vista prima della scelta e segui i due percorsi separatamente.

```tale
pubblica funzione scegli(n: Intero da 0 a 255) restituisce Intero
    garantisce { risultato == n }
{
    sia dati = spazio(2)
    scrivi dati[0] = n
    sia vista = osserva dati[0, 1]
    se n == 0 {
        sia altro = sposta dati
        altro[0]
    } altrimenti {
        vista[0]
    }
}
```

| Punto del calcolo | Con n uguale a 0 | Con n uguale a 17 |
| --- | --- | --- |
| Dopo la scrittura | Il byte 0 contiene 0 | Il byte 0 contiene 17 |
| Prima del trasferimento | Nessun uso futuro del prestito nel ramo | La vista sarà letta nel secondo ramo |
| Lettura | `altro[0]` legge 0 | `vista[0]` legge 17 |
| Uscita | `altro` rilascia lo spazio | `dati` rilascia lo spazio |

Aggiungi nella prima uscita una lettura che contribuirebbe al risultato con
zero. Si conserva lo stesso valore per tutti gli ingressi. Cambia però il
diritto necessario a eseguire il trasferimento.

```tale rifiuta: non puoi spostare «dati»
pubblica funzione scegli(n: Intero da 0 a 255) restituisce Intero
    garantisce { risultato == n }
{
    sia dati = spazio(2)
    scrivi dati[0] = n
    sia vista = osserva dati[0, 1]
    se n == 0 {
        sia altro = sposta dati
        altro[0] + vista[0]
    } altrimenti {
        vista[0]
    }
}
```

Il lettore mostra tre punti. La riga di `osserva` apre il prestito. La riga
di `sposta` richiede la proprietà libera. Il nuovo termine `vista[0]`
prolunga il prestito oltre quel trasferimento. Per conservare una somma
di due letture, copia prima la lettura in un intero con `sia prima = vista[0]`
e usa `altro[0] + prima`. La copia può attraversare il trasferimento.

## Riconoscere il controllo che blocca la compilazione

Una scrittura deve depositare un byte valido anche se la prossima istruzione
lo cancella. In `negativo` aggiungi, subito dopo `sia dati = spazio(8)`,
la riga `scrivi dati[0] = tono + 1`. La scrittura originale subito dopo
la coprirebbe. A tono 255 il valore provvisorio vale 256. La prova respinge
la nuova versione prima che il generatore possa eliminare la scrittura.

| Domanda | Come controllarla sul foglio |
| --- | --- |
| Chi possiede il blocco? | Segui i trasferimenti dal nome introdotto da `spazio`. Su ogni uscita rilascia soltanto l’ultimo proprietario. |
| Quale prestito è vivo? | Parti dall’ultimo accesso e risali fino all’origine, includendo le viste figlie. |
| Quale valore leggo? | Fissa un percorso e un byte assoluto. Cerca all’indietro la prima scrittura su quel byte dello stesso blocco. |
| Il valore può diventare un byte? | Usa [i requisiti](contratti.md) e le guardie necessarie per arrivare alla scrittura. Controlla prima ogni operazione, poi l’intervallo da 0 a 255. |

Il compilatore sostituisce le letture con i valori scalari visibili in quel
punto. Una seconda lettura della traccia controlla questa sostituzione. Per
esaminare il piano usa `./talec esempi/prestito.tale --piano`. La riserva
logica di otto byte può scomparire dal calcolo ARM64. I controlli sui percorsi
si svolgono anche in questo caso.

La [semantica proposta](semantica.md) permette di distinguere l’esito di
un’espressione dal percorso che la produce. Il [controllo dei permessi](permessi.md)
spiega perché due scritture indipendenti richiedono intervalli disgiunti.
La sintassi disponibile oggi delimita i prestiti con nomi, porzioni e usi
nel modulo.
