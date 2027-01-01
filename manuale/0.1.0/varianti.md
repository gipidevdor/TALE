<!-- SPDX-License-Identifier: Apache-2.0 -->

# Varianti ed esame dei casi

Una risposta può contenere una misura, segnalare un guasto con un codice
oppure indicare che il sensore è spento. Con una variante scegli un solo
caso e porti con te esattamente i dati che servono per quel caso.

## Dichiarare le alternative

Una dichiarazione inizia con `variante`, il nome e gli eventuali
[parametri di tipo](tipi.md). Fra graffe elenca i casi separati da virgole.
Ogni caso può portare un dato. Per portarne diversi raccoglili in una
struttura. Per costruire un valore indica il tipo concreto, il punto e
il nome del caso. Aggiungi le parentesi soltanto se passi il dato.

```tale
variante Risposta[T] { Misura(T), Guasto(Intero), Spento }

pubblica funzione leggi(dato: Risposta[Intero]) restituisce Intero
    richiede { esamina dato {
        caso Misura(n) { 0 <= n e n <= 100 }
        caso Guasto(codice) { 1 <= codice e codice <= 9 }
        caso Spento { vero }
    } }
    garantisce { risultato >= -9 e risultato <= 100 }
    garantisce { risultato == 0 implica dato == Risposta[Intero].Misura(0) }
{
    esamina dato {
        caso Misura(n) { n }
        caso Guasto(codice) { -codice }
        caso Spento { 100 }
    }
}
```

Qui `Risposta[Intero].Misura(0)` è una lettura valida.
`Risposta[Intero].Guasto(3)` richiede un codice e produce −3.
`Risposta[Intero].Spento` si costruisce senza parentesi. La funzione
assegna 100 sia al sensore spento sia alla misura massima. Per mantenere
distinti anche questi esiti, restituisci la variante stessa oppure riserva
un valore esterno agli intervalli dei due casi con dato.

## Esaminare un valore nel corpo e nel contratto

`esamina` sceglie il ramo corrispondente al caso attivo. Il legame
`codice` è visibile soltanto dentro quel ramo. Ogni caso compare una
volta, tutti i rami hanno lo stesso tipo e solo quello scelto viene
valutato. La copertura è obbligatoria anche per i casi che il requisito
esclude. Per esaminare una variante restituita usa `esamina risultato`
dentro `garantisce` e scrivi una proprietà logica per ogni alternativa.

Salva l’esempio in `leggi.tale`. Modifica il ramo finale del calcolo in
`caso Spento { 0 }`. L’intervallo della prima garanzia resta valido.
La seconda garanzia respinge proprio il sensore spento. Eliminando invece
l’intero ramo il compilatore segnala che manca il caso `Spento` prima
di verificare le garanzie.

### Quanti casi si possono costruire?

**Proposta R1.** Racchiudi la rappresentazione nella
[dichiarazione nominale](tipologia.md). Prova a sostituire a `T` una
tipologia priva di elementi nella seguente definizione.

```text
tipologia Vuoto { variante {} }
tipologia Opzione[T] { variante { Nessuno, Qualcuno(T) } }
```

Le etichette di `Opzione[Vuoto]` sono due. Solo
`Opzione[Vuoto].Nessuno` fornisce un elemento perché il secondo
costruttore richiederebbe un dato di `Vuoto`. La copertura dell’esame
conta entrambe le alternative dichiarate. Nel ramo di `Qualcuno` il
dato legato avrebbe tipo `Vuoto`, quindi quel ramo è irraggiungibile.
Su `Vuoto` manca perfino il primo ramo richiesto dalla [grammatica](grammatica.md).
Per escludere un percorso che produrrebbe un dato di questo tipo, dimostrane
l’impossibilità. Con `Opzione[Logico]` il secondo caso ammette due dati e il totale
sale a tre. Confronta le [leggi della libreria](libreria.md).

## Leggere una riga di dati

Conta i casi da zero nell’ordine della dichiarazione. Dopo l’indice
riserva posto ai dati di **tutti** i casi, ciascuno secondo il proprio
tipo. Metti zero in ogni parola inattiva. Anche quando il caso scelto è
senza dato, la riga deve avere la larghezza dell’intera variante. Per
`Spento` scrivi `2 0 0`. La riga `2` da sola è incompleta.

| Riga per `leggi` | Caso | Risposta |
| --- | --- | ---: |
| `0 0 0` | Misura zero | 0 |
| `0 8 0` | Misura otto | 8 |
| `1 0 3` | Guasto con codice tre | −3 |
| `2 0 0` | Spento | 100 |

```sh
printf '0 0 0\n0 8 0\n1 0 3\n2 0 0\n' | ./talec leggi.tale
```

Parti dalla riga valida `1 0 3`. L’indice 1 seleziona `Guasto`, la seconda
parola riserva il posto della misura e la terza contiene il codice 3.
Il ramo scelto restituisce −3. Cambia ora una parola per volta.

- Con `1 8 3` la posizione della misura contiene 8, benché il caso attivo
  sia `Guasto`. Il lettore respinge la rappresentazione prima di applicare
  il contratto.

- Con `1 0 0` ogni parola è al suo posto. Il requisito di `Guasto` ammette
  però solo codici da 1 a 9, quindi esclude lo zero.

Per vedere che cosa decide il solo indice, confronta `1 3 0` e `0 3 0`.
Il primo ingresso mette 3 nel posto inattivo della misura. Nel secondo,
la stessa coppia di parole rappresenta una misura valida di valore 3.

## Distinguere costanti intere

Su una variante il compilatore conosce tutti i nomi e può segnalarti quale
ramo manca. Un intero può assumere valori che nessuna delle etichette elenca.
Per questo i [casi numerici](espressioni.md#distinguere-più-casi) richiedono
un ultimo ramo `altrimenti`.

```tale
pubblica funzione direzione(codice: Intero) restituisce Intero
    garantisce { risultato == 0 implica codice != -1 e codice != 1 }
{
    esamina codice {
        caso -1 { -1 }
        caso 1 { 1 }
        altrimenti { 0 }
    }
}
```

Per 2 ottieni 0, perché il secondo caso riconosce esattamente 1. La garanzia
dice che un risultato nullo esclude i codici −1 e 1. Chiede anche l’inverso?
Prova a restituire 1 in `altrimenti`. Per imporre lo zero a ogni altro codice
aggiungi `garantisce { codice != -1 e codice != 1 implica risultato == 0 }`.

Tutti i rami devono avere lo stesso tipo. In un modulo con tipi composti
puoi costruire in ciascuno la stessa struttura o la stessa variante.

## Fissare una capienza

Leggi la dichiarazione della lista come una variante. Il caso `Fine` senza
dato viene per primo. Il caso `Nodo` contiene una testa e una coda. La
capienza limita quante volte puoi scegliere `Nodo` lungo lo stesso percorso.

```tale
variante Lista[T] fino a 2 { Fine, Nodo(Passo[T]) }
struttura Passo[T] { testa: T, coda: Lista[T] }

pubblica funzione inserisci(coda: Lista[Intero], valore: Intero) restituisce Lista[Intero]
    richiede { esamina coda {
        caso Fine { vero }
        caso Nodo(passo) { passo.coda == Lista[Intero].Fine }
    } }
    garantisce { esamina risultato {
        caso Fine { falso }
        caso Nodo(passo) { passo.testa == valore e passo.coda == coda }
    } }
{
    Lista[Intero].Nodo(Passo[Intero] { testa: valore, coda: coda })
}
```

Leggi insieme il requisito e la garanzia. Se la coda è `Fine` puoi inserire
subito. Se è un nodo, la sua coda deve essere `Fine`. Restano così al massimo
un nodo già presente e il nuovo nodo. La garanzia esclude `Fine` come
risultato e fissa entrambi i campi del passo.

Perché controllare la coda se tutte le teste valgono zero? Nelle cinque parole
`1 0 1 0 0` i due indici 1 segnalano due nodi occupati. Il requisito respinge
questa coda. Senza il requisito fallisce la [prova di capienza](obblighi.md#quando-si-può-aggiungere-un-nodo).
Per calcolare quante parole occorrono e provare l’inserimento da riga
di comando segui [la lista con posti riservati](alberi.md#una-lista-con-posti-riservati).

## Consumare una lista di lunghezza variabile

Senza `fino a` puoi usare la stessa coppia di tipi per contare i nodi.
Dichiara i due tipi e una sola funzione pubblica che restituisce un intero.
Il primo parametro è la lista. Puoi aggiungere un accumulatore intero.

Leggi il [programma completo di `conta`](alberi.md#una-lista-da-leggere-una-volta).
Confronta il passo che riceve `Nodo(passo)` con quello di `inserisci`. Qui
il risultato di un ramo è un intero. Il costruttore serve soltanto a
distinguere i due casi durante la lettura.

Nella riga `42 3 2 7 11`, 42 è il totale iniziale, 3 è il numero di nodi
e 2, 7, 11 sono le teste. Cambia le tre teste in zeri. Il conteggio resta 45
perché `conta` usa soltanto la lunghezza. Una funzione che somma i dati usa
invece la testa per calcolare il nuovo accumulatore.

Con `variante Naturale { Zero, Successore(Naturale) }` il predecessore è
l’unico dato di `Successore`. Puoi quindi esprimere tre passi soltanto con
la lunghezza 3. Confronta le [righe di ingresso](alberi.md#una-lista-da-leggere-una-volta)
di `conta` e del programma sui naturali.

## Scegliere la rappresentazione ricorsiva

Per restituire l’intera lista dopo un inserimento usa `fino a`. La riga
ha sempre la stessa larghezza, anche se la lista è vuota. Per contare gli
elementi con `conta` scrivi invece l’accumulatore, la lunghezza e una testa
per elemento, separati da uno spazio.

Per combinare due risultati usa una variante con un caso terminale e una
struttura che contenga i due figli nell’ordine dei campi. Ogni sottoalbero
precede il genitore sulla riga. La misura `nodi(dati)` conta i rami interni. Segui la
[lettura in ordine postfisso](alberi.md#leggere-l-albero-in-ordine-postfisso)
per ricostruire il valore a partire dai figli.
