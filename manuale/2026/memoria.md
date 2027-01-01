<!-- SPDX-License-Identifier: Apache-2.0 -->

# Memoria locale e prestiti

Per calcolare il negativo di un’immagine, ogni tono da 0 a 255 diventa
`255 - tono`. Proviamo a tenere l’originale e il negativo in due zone
dello stesso blocco. Il compilatore deve stabilire quali byte puoi usare
in ogni punto del calcolo.

## Riservare, scrivere e leggere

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

Ottieni 255, 238 e 0. I due estremi provano che i byte ammettono sia
il minimo sia il massimo. Con 17 puoi distinguere una lettura dell’originale
da quella del negativo.

`spazio(8)` riserva otto byte locali numerati da 0 a 7. La capienza
richiede un numero o una costante intera da 1 a 4096. All’inizio ogni
byte attende una scrittura. Leggere `dati[1]` subito dopo aver inizializzato
`dati[0]` dà un errore. Una scrittura inizializza soltanto il byte indicato.

Scrivi `scrivi nome[indice] = espressione` su una riga e vai a capo.
Usa un’espressione scalare senza chiamate. Il verificatore deve provare
che ogni scrittura produce un intero tra 0 e 255, anche se la scrittura
successiva lo sostituisce senza averlo letto. Alza il massimo del requisito
a 256 per vedere quale ingresso rende impossibile la prima scrittura.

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

Nel ramo `tono == 0` l’ultimo uso di `uscita` è la scrittura prima del
bivio. Il proprietario può quindi scrivere di nuovo sul byte 4. Nell’altro
ramo il prestito resta attivo fino alla lettura finale.

Cambia solo `blocco[4]` nell’ultima espressione del primo ramo in `uscita[0]`.
Il risultato numerico sarebbe ancora 255. Ora però la scrittura precedente
passa per il proprietario mentre la vista esclusiva serve ancora. Leggi nella
diagnosi la posizione del conflitto, la nascita del prestito e il suo ultimo
uso. Per correggere il programma usa lo stesso permesso per la scrittura
e la lettura oppure anticipa l’ultima lettura e conservane una copia.

## Controllare i percorsi

Usa gli spazi locali nelle funzioni scalari, con `se` per scegliere il
percorso. Alla confluenza un byte è leggibile solo se è inizializzato
su entrambe le uscite. Qui il primo ramo conserva una copia del byte
prima di azzerarlo.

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
