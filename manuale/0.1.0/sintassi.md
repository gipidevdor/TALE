<!-- SPDX-License-Identifier: Apache-2.0 -->

# Scrivere e mettere alla prova un contratto

Leggi la firma come una frase. «La funzione pubblica massimo, dati due
interi, restituisce un intero». Quale clausola obbliga a scegliere uno dei
due valori ricevuti? Prova con la coppia 3 e 7 e con il valore estraneo 8.

## Come leggere un contratto

Salva il testo in `massimo.tale`. È lo stesso calcolo del
[primo programma](inizio.md), con un nome per il confronto.

```tale
pubblica funzione massimo(primo: Intero, secondo: Intero) restituisce Intero
    garantisce { risultato >= primo }
    garantisce { risultato >= secondo }
    garantisce { risultato == primo o risultato == secondo }
{
    sia scegliPrimo = primo > secondo
    se scegliPrimo { primo } altrimenti { secondo }
}
```

Dopo `restituisce` leggi il tipo del valore che devi produrre.
Ciascun `garantisce` aggiunge una proprietà da dimostrare. Qui tutti gli
interi sono ammessi. Quando serve una restrizione usa `richiede` oppure
un [intervallo nella firma](grammatica.md#intervalli-dipendenti).
Il numero di parole di ingresso dipende dai
[campi delle strutture](tipi.md#contare-le-parole-di-una-firma).
Per esempio una misura e lo stato del sensore possono occupare due parole
e costituire un unico parametro.

## Un nome locale per la scelta

Il [legame](espressioni.md#dare-un-nome-a-un-espressione) `scegliPrimo`
rappresenta la risposta alla domanda «il primo valore supera il secondo?».
A parità la risposta è falsa e il secondo ramo fornisce il valore comune.
Il confronto ha tipo `Logico`. Se scrivi `se scegliPrimo { scegliPrimo }`
al posto della prima parte della scelta, il ramo vero produce un logico
e quello falso continua a produrre un intero. Il controllo si ferma prima
di cercare un ingresso che violi una garanzia.

## Perché servono tre garanzie

Prova a ingannare una sola clausola. Un numero maggiore di entrambi gli
ingressi rispetta le prime due disuguaglianze e viola la terza garanzia.
Sostituisci tutto il corpo con il frammento seguente.

```tale frammento
{
    se primo == 3 e secondo == 7 { 8 }
    altrimenti { se primo > secondo { primo } altrimenti { secondo } }
}
```

Con 7 e 3 il programma dà ancora 7. Con 3 e 7 dà 8. Su questa sola coppia
il verificatore respinge la terza garanzia. Toglila da una copia e ripeti
la prova. Il calcolo passa anche con la modifica. Per riconoscere una
promessa troppo debole cerca un [risultato estraneo](contratti.md#descrivere-il-risultato)
che tutte le clausole consentono. Ripristina la prima versione prima di
proseguire.

## Una chiamata con contratto

Apri [area](../../esempi/area.tale) e segui la chiamata `quadrato(misura)`.
La funzione pubblica accetta lati da 0 a 100. La privata deve poter calcolare
il quadrato di ogni intero da 0 a 3 037 000 499. Come si trova questo estremo?

- Il suo quadrato vale 9 223 372 030 926 249 001 e rientra nei 64 bit con segno.
- Il quadrato del numero successivo vale 9 223 372 037 000 250 000 e supera
  il massimo che il compilatore ammette per [`Intero`](lessico.md#numeri-e-costanti).

Il limite della privata protegge il prodotto anche se aggiungi al modulo
una seconda funzione che calcola il quadrato di un lato maggiore di 100.

La promessa `risultato == misura * misura` consente di provare che l’area
resta fra 0 e 10 000. Per separare i due obblighi fai due copie
del sorgente. In ciascuna cambia una sola clausola e ripeti la
[verifica](verifica.md) sul file interessato.

| Modifica | Dato da provare | Obbligo che fallisce |
| --- | --- | --- |
| Alza a 3 037 000 500 il massimo della sola misura pubblica. | `misura = 3037000500` | L’argomento esce dal dominio di `quadrato`. |
| Lascia il limite a 100 e cambia la garanzia di `quadrato` in `garantisce { risultato >= 0 }`. | `misura = 2` | Il contratto privato consentirebbe 10 001 e impedisce di provare il massimo dell’area. |

Nella prima copia alza a 3 037 000 500 anche il massimo del parametro
`misura` in `quadrato`.
La chiamata sarebbe ammessa, ma la moltiplicazione nella funzione privata fallisce
proprio a quell’estremo. Abbassa di uno entrambi i massimi. Il prodotto
rientra nei 64 bit, ma già a 101 l’area vale 10 201. Per rispettare tutte
le garanzie dell’esempio ripristina il limite pubblico di 100.

Nella seconda prova distingui il valore che il contratto permette da quello
che il corpo calcola. Su 2 il corpo produce 4. Puoi usare al ritorno
soltanto le [proprietà pubblicate](contratti.md#distinguere-il-contratto-dal-corpo)
dalla funzione ordinaria, anche se ne hai appena letto il corpo.

## Usare una funzione di un altro file

Nella stessa cartella di `massimo.tale` crea `fascia.tale`. La funzione
porta a 10 i valori inferiori alla soglia e conserva gli altri.

```tale
usa massimo

pubblica funzione fascia(valore: Intero) restituisce Intero
    garantisce { risultato >= 10 }
    garantisce { risultato == valore o risultato == 10 }
{ massimo(valore, 10) }
```

Salva entrambi i file accanto a `talec` ed esegui questi due comandi.

```sh
./talec fascia.tale --verifica
printf '%s\n' -3 10 15 | ./talec fascia.tale
```

Attendi 10, 10 e 15. Il primo dato sceglie la soglia, il terzo conserva
il proprio valore. A 10 i due argomenti coincidono. Prova a scambiare
gli argomenti di `massimo` e a ripetere la verifica. Il contratto consente
di ricavare le stesse conclusioni. Per la ricerca dei file e l’ordine di
verifica consulta le [regole sui moduli](funzioni.md#usare-una-funzione-di-un-altro-file).

Confronta le due possibili posizioni di `+ 1` prima di cambiare il sorgente.

| Espressione | Con 8 | Con 15 |
| --- | --- | --- |
| `massimo(valore, 10) + 1` | 11 | 16 |
| `massimo(valore, 10 + 1)` | 11 | 15 |

La prima espressione aumenta il risultato della scelta. La seconda alza
la soglia. Con 8 ottieni 11 in entrambi i casi. Serve un dato come 15 per
distinguere i due calcoli. La prova con 8 rivela però un altro errore.
La seconda garanzia ammette solo 8 e 10, quindi esclude 11.

Verifica le due copie separatamente. Nella prima, che cosa succede se passi
a `fascia` il massimo del [tipo eseguibile](tipi.md#intero-e-logico)? La scelta
conserva quel valore e l’addizione successiva supera il limite di un’unità.

## Dal singolo carattere alla sequenza

Il codice ASCII della cifra `0` è 48. Quello di `9` è 57. Salva in
`cifre.tale` questa funzione che traduce ogni cifra nel corrispondente
intero e restituisce −1 per gli altri codici.

```tale
pubblica funzione cifre(codici: Sequenza di Intero) restituisce Sequenza di Intero
{ per ogni (codice) in (codici) calcola cifra(codice) }

funzione cifra(codice: Intero) restituisce Intero
    garantisce { risultato >= -1 e risultato <= 9 }
    garantisce { codice < 48 o codice > 57 o risultato == codice - 48 }
{
    sia valore = codice - 48
    se codice < 48 { -1 }
    altrimenti se codice > 57 { -1 }
    altrimenti { valore }
}
```

```sh
printf '%s\n' 48 32 57 -9223372036854775808 | ./talec cifre.tale
```

I risultati sono 0, −1, 9 e −1. Segui l’ultima riga. Il primo confronto
è vero e il ramo scelto restituisce −1. La sottrazione a cui `sia` dà il
nome `valore` si esegue soltanto nel ramo riservato alle cifre. Se usi
`valore` nel primo ramo, sottrarre 48 al minimo intero porta il calcolo
sotto il limite.

Controlla ora la promessa su 32, il codice dello spazio. La prima garanzia
ammette ogni intero fra −1 e 9. La seconda è già vera perché 32 è minore
di 48. Il corpo restituisce −1, ma anche 0 soddisferebbe il contratto.
Per imporre il segnale di assenza aggiungi
`garantisce { (codice < 48 o codice > 57) implica risultato == -1 }`.
Per esplicitare la regola sulle cifre puoi riscrivere la seconda garanzia
come `codice >= 48 e codice <= 57 implica risultato == codice - 48`.

Nella [sequenza](tipi.md#applicare-una-funzione-a-una-o-due-sequenze) ogni
riga conserva la propria posizione. Per ripetere un passo sullo stesso
dato vedi [`ripeti`](funzioni.md#ripetere-un-passo). Per sommare i byte
già consumati serve lo stato di una [scansione](scansione.md).

## Quale informazione deve restare distinta?

In `esempi/lettura.tale` il codice 48 produce `Esito[Intero].Valore(0)`.
Con 47 manca la cifra e l’esito è `Esito[Intero].Vuoto`. Il programma
restituisce rispettivamente 0 e −1. Se cambi −1 in 0, i due ingressi
producono lo stesso risultato. Solo il secondo viola il contratto.

Guarda ora `esempi/esito.tale`. Sul canale di uscita un sensore acceso che
misura zero produce `0 0`. Un sensore spento produce `1 0`. La prima parola
identifica l’alternativa. La seconda contiene la misura o lo zero richiesto
per un campo inattivo. Confronta la [forma dell’esito](varianti.md)
con le [colonne della firma](esecuzione.md#tradurre-la-firma-in-colonne).

## Costrutti compilati e interfacce da progettare

Quando hai due alternative su una condizione, scrivi `se`. Per più
etichette intere distinte usa [`esamina`](espressioni.md#distinguere-più-casi).
Per dare un nome a una condizione puoi scegliere fra un
[predicato](contratti.md#dare-un-nome-a-una-condizione) e una
[funzione privata logica](funzioni.md). Il primo si espande anche nei
requisiti. La seconda si chiama nel corpo e deve mantenere la sua promessa.

### Forme proposte per i prossimi programmi

Le righe della tabella sono ipotesi per edizioni successive. R1 propone
una sintassi precisa per [`Indice(n)`](tipi.md#raffinamenti-componibili-di-r1)
e per [due vincoli sui parametri generici](tipi.md#generici-di-r1).
Tratti, cicli e concorrenza rimangono temi aperti.
La [grammatica dell’edizione](grammatica.md) definisce che cosa puoi già
scrivere. Per esempio, confronta l’ipotesi `Indice(n)` con gli
[intervalli dipendenti](grammatica.md#intervalli-dipendenti) già disponibili
e i prestiti di testo con le [viste sui byte](viste.md).

| Costrutto | Come si potrebbe scrivere | Prova di accettazione |
| --- | --- | --- |
| Nomi qualificati | `modulo Lettura` e `usa Lettura.cifra` | Distinguere due funzioni omonime in moduli diversi. |
| Tratti | `tratto Ordinabile { funzione precede(a: Sé, b: Sé) restituisce Logico }` | Richiedere un’implementazione univoca per ogni tipo usato con il vincolo `T: Ordinabile`. |
| Tipi dipendenti | `funzione leggi(n: Naturale, i: Indice(n)) restituisce Intero` | Ammettere il valore 2 per `n == 3` ed escluderlo per `n == 2`. |
| Prestiti | `testo: prestito di Testo` e `testo: prestito esclusivo di Testo` | Ammettere più lettori e impedire una scrittura durante la lettura. |
| Cicli | `mentre i < n conserva { i >= 0 e i <= n } diminuisce { n - i } { i = i + 1 }` | Verificare l’invariante all’ingresso e dopo ogni passo, e la discesa della misura naturale. |
| Prove nominate | `lemma passo(n: Intero) dimostra { n < n + 1 }` | Ammettere il riuso solo dopo avere controllato la derivazione sugli interi matematici. |
| Effetti | `effetti { lettura(ingresso), scrittura(uscita) }` | Segnalare una scrittura su una destinazione diversa anche attraverso una chiamata. |
| Concorrenza | `sia conteggio = avvia conta(dati)` e `attendi conteggio` | Restituire il valore al chiamante e impedire l’accesso simultaneo allo stesso prestito esclusivo. |
