<!-- SPDX-License-Identifier: Apache-2.0 -->

# Una scelta al limite degli interi

Quanto vale il successivo del massimo intero di TALE? Per un contatore
circolare scegliamo zero. Il programma deve calcolare il successivo ordinario
in tutti gli altri casi. Con questo esempio possiamo seguire una stessa
espressione dalla firma ai passi di esecuzione e individuare quale regola
smette di valere quando cambiamo una parola.

## Scrivere il contratto

Salva la funzione in `contatore.tale`. I due intervalli includono gli estremi.
Il massimo è $M=2^{63}-1$. Le clausole dividono il dominio in due parti
disgiunte che coprono ogni ingresso ammesso.

```tale
pubblica funzione contatore(x: Intero da 0 a 9223372036854775807)
    restituisce Intero da 0 a 9223372036854775807
    garantisce { x == 9223372036854775807 implica risultato == 0 }
    garantisce { x < 9223372036854775807 implica risultato == x + 1 }
{
    se x == 9223372036854775807 { 0 } altrimenti { x + 1 }
}
```

La prima garanzia stabilisce il punto di ritorno a zero. La seconda usa
un’implicazione per descrivere l’incremento. Con entrambe le garanzie,
ogni ingresso ammesso determina un solo risultato. Per sapere quali
proprietà siano deducibili dalla sola firma, copri le due clausole con
una mano. Riusciresti a escludere una funzione che restituisce sempre zero?

```sh
./talec contatore.tale --verifica
printf '0\n9223372036854775806\n9223372036854775807\n' | ./talec contatore.tale
```

| Ingresso | Condizione | Espressione scelta | Uscita |
| --- | --- | --- | --- |
| 0 | falsa | `0 + 1` | 1 |
| 9223372036854775806 | falsa | `9223372036854775806 + 1` | 9223372036854775807 |
| 9223372036854775807 | vera | `0` | 0 |

## Leggere una formula

Le lettere servono a parlare del programma. Leggi ogni riga della
tabella come una frase.

| Scrittura | Lettura nel nostro esempio |
| --- | --- |
| $I$ e $L$ | Tipo degli interi con segno e tipo dei valori logici. |
| $\Gamma=(x:I,q:L)$ | Nel contesto conosciamo il tipo del parametro e quello del confronto già calcolato. |
| $\Gamma\vdash x+1:I$ | Dalle dichiarazioni si ricava il tipo della somma. |
| $\rho(x)=M$ | In questa chiamata il nome `x` ha il valore massimo. |
| $\rho\models\Gamma$ | I valori assegnati ai nomi rispettano i tipi dichiarati. |
| $D_\rho(e)$ | L’esito che le equazioni assegnano all’espressione $e$ in quell’ambiente. |
| $V(a)$ ed $E$ | Un valore ottenuto con successo e l’errore aritmetico del modello scalare. |
| $e\to^* r$ | Con zero o più passi di riduzione si arriva da $e$ a $r$. |
| $A\Rightarrow B$ | Ogni volta che vale A deve valere anche B. |
| $A\Longleftrightarrow B$ | Le due implicazioni valgono entrambe. |

Nelle [regole di inferenza](semantica.md#regole-di-inferenza) una linea
orizzontale separa le ipotesi dalla conclusione. Per assegnare un tipo alla
scelta servono tre premesse. Qui $q$ è il valore di `x == 9223372036854775807`.
Il confronto appartiene al linguaggio completo. Il frammento studiato
nel modello riceve già quel valore come dato logico.

$$
\frac{\Gamma\vdash q:L \qquad \Gamma\vdash 0:I \qquad \Gamma\vdash x+1:I}
     {\Gamma\vdash s(q,0,x+1):I}
$$

Le tre premesse valgono anche per $x=M$. La terza ci dice quale tipo ha
la somma. Per provare che l’addizione si può eseguire in sicurezza dobbiamo
ancora sapere quando il programma la raggiunge.

## Usare gli assiomi per scegliere il ramo

Applica la regola C4 del [sistema assiomatico](teoria.md).
Useremo la notazione $s$ e $V$ della [semantica operazionale](semantica.md). Per $x=M$ il
confronto è vero. C4 seleziona il primo ramo e C1 dà il valore del letterale.

$$
D_\rho(s(q,0,x+1))=D_\rho(0)=V(0).
$$

Per $x=M-1$ il confronto è falso. C4 seleziona la somma. C2 legge il
parametro, C1 legge la costante e C3 controlla la somma sui due valori.

$$
D_\rho(s(q,0,x+1))=D_\rho(x+1)=V(M).
$$

Considera ora un ingresso qualsiasi del secondo ramo. Dalla firma hai
$0\le x\le M$ e dalla scelta hai $x\ne M$. Poiché gli interi sono discreti,
$x\le M-1$. Sommando uno ottieni $1\le x+1\le M$. Questa disuguaglianza
dimostra insieme la sicurezza della somma e l’appartenenza del valore al
tipo promesso. Per la seconda garanzia devi conservare anche l’uguaglianza
fra l’espressione calcolata e quella indicata nella promessa.

## Riconoscere tre rifiuti distinti

Riparti ogni volta dal programma originale. La posizione della prima
diagnosi aiuta a capire quale domanda sta ponendo il compilatore.

**Tipo.** Sostituisci lo zero del corpo con `falso`. Il ramo vero produce
un `Logico` e il ramo falso un `Intero`. Manca la premessa che consente di
assegnare lo stesso tipo ai due rami. Il compilatore segnala la scelta alla riga 6.

```tale rifiuta: i due rami di «se» devono avere lo stesso tipo
pubblica funzione contatore(x: Intero da 0 a 9223372036854775807)
    restituisce Intero da 0 a 9223372036854775807
    garantisce { x == 9223372036854775807 implica risultato == 0 }
    garantisce { x < 9223372036854775807 implica risultato == x + 1 }
{
    se x == 9223372036854775807 { falso } altrimenti { x + 1 }
}
```

**Sicurezza.** Cambia il confronto del corpo in `<`. Per $x=M$ il ramo
falso ora esegue $M+1$. I due rami continuano ad avere tipo intero.
L’esecuzione della somma produrrebbe $E$ proprio all’estremo incluso.

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione contatore(x: Intero da 0 a 9223372036854775807)
    restituisce Intero da 0 a 9223372036854775807
    garantisce { x == 9223372036854775807 implica risultato == 0 }
    garantisce { x < 9223372036854775807 implica risultato == x + 1 }
{
    se x < 9223372036854775807 { 0 } altrimenti { x + 1 }
}
```

**Contratto.** Ripristina la guardia e sostituisci il primo ramo con 1.
Tutte le operazioni rientrano nei limiti. L’ingresso $M$ produce un valore
ammesso dal tipo di uscita che viola la prima promessa esplicita.

```tale rifiuta: Garanzia violata alla riga 3
pubblica funzione contatore(x: Intero da 0 a 9223372036854775807)
    restituisce Intero da 0 a 9223372036854775807
    garantisce { x == 9223372036854775807 implica risultato == 0 }
    garantisce { x < 9223372036854775807 implica risultato == x + 1 }
{
    se x == 9223372036854775807 { 1 } altrimenti { x + 1 }
}
```

## Dall’esempio al teorema

La [teoria dei tipi](fondamenti.md) giustifica l’uso delle dichiarazioni
nell’albero di derivazione. Gli [intervalli dipendenti](dipendenti.md)
permettono di ripetere la prova quando il limite viene da un parametro.
La [semantica operazionale](semantica.md) confronta il calcolo a piccoli
passi, l’interprete astratto e la macchina a pila. Il teorema quantifica
su ogni ambiente ben tipato del frammento. Per applicarlo alla funzione
intera occorre giustificare anche la traduzione della guardia e dei controlli
d’ingresso.

**Esercizio.** Riduci entrambi i massimi della firma a 9 e sostituisci
con 9 anche le tre occorrenze del massimo nelle guardie e nelle garanzie.
Prova poi a introdurre di nuovo `<` nel corpo al posto di `==`.
Quale delle tre diagnosi precedenti è ancora possibile per 9?

**Soluzione.** La somma $9+1$ è rappresentabile. Il valore 10 viola
l’intervallo di ritorno e la promessa di tornare a zero. Anche per
$x=0$ la guardia alterata sceglie 0, mentre il contratto richiede 1.
La verifica deve quindi segnalare una garanzia violata. Il risolutore
può scegliere un testimone diverso da 9.
