<!-- SPDX-License-Identifier: Apache-2.0 -->

# Una scelta al limite degli interi

Un **contatore circolare** mostra 0, 1, 2 e così via fino al massimo di
`Intero64`. Al passo successivo riparte da zero. Come puoi dimostrare che
l’addizione rimane sicura anche quando la firma ammette il massimo?

Seguiamo il calcolo dalla firma all’esecuzione. Alla fine cambieremo a turno
una parola, un operatore e un numero per riconoscere tre errori diversi.

## Scrivere il contratto

Salva la funzione in `contatore.tale`. Per il parametro e il risultato
scegliamo la [base a 64 bit](specifica.md#valori-e-rappresentazioni-nella-0-1-0).
Gli intervalli comprendono entrambi gli estremi. Nelle formule indichiamo
il massimo con $M=2^{63}-1$.

Leggi le due clausole `garantisce` come altrettanti casi. La prima riguarda
un solo ingresso, quello in cui il contatore ha raggiunto il massimo. La
seconda riguarda tutti i valori da zero a $M-1$. Per capire quale promessa
si applica a un dato ingresso basta confrontarlo con $M$.

```tale
pubblica funzione contatore(x: Intero da 0 a 9223372036854775807)
    restituisce Intero da 0 a 9223372036854775807
    garantisce { x == 9223372036854775807 implica risultato == 0 }
    garantisce { x < 9223372036854775807 implica risultato == x + 1 }
{
    se x == 9223372036854775807 { 0 } altrimenti { x + 1 }
}
```

L’intervallo di ritorno dà già una garanzia. Per capire quanto aggiungono
le due clausole esplicite, coprile per un momento. Una funzione che
restituisse sempre zero rispetterebbe i limiti del tipo di ritorno.

Scopri ora la seconda clausola e prova l’ingresso 4. La condizione è vera,
quindi il risultato deve essere 5. Per $x=M$ la condizione della seconda clausola è invece falsa. Resta da stabilire che cosa restituire, ed è
proprio ciò che precisa la prima clausola.

```sh
./talec contatore.tale --verifica
printf '0\n9223372036854775806\n9223372036854775807\n' | ./talec contatore.tale
```

| Ingresso | Condizione | Espressione scelta | Uscita |
| --- | --- | --- | --- |
| 0 | falsa | `0 + 1` | 1 |
| 9223372036854775806 | falsa | `9223372036854775806 + 1` | 9223372036854775807 |
| 9223372036854775807 | vera | `0` | 0 |

Confronta le ultime due righe. Quando l’ingresso passa da $M-1$ a $M$,
il risultato passa da $M$ a zero. La scelta precede la somma. Invertendo
l’ordine, per correggere il valore a posteriori dovresti prima rappresentare
$2^{63}$ come intero con segno a 64 bit. La prova della sicurezza dovrà
quindi tener conto del ramo che raggiungi.

## Leggere una formula

Per leggere le formule, riprendi la funzione `contatore`. La lettera $x$
indica il parametro, $q$ indica il risultato del confronto con il massimo
e $e$ indica l’espressione che sceglie fra i due rami. Puoi sostituire a
$x$ prima il massimo e poi il suo predecessore. La regola che assegna un
tipo all’espressione rimane la stessa, mentre cambia il ramo eseguito.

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
Il confronto appartiene al linguaggio completo. Nel modello astratto
l’ambiente può assegnare alla guardia qualunque valore logico. Per applicare
le regole al corpo di `contatore`, considera soltanto gli ambienti che
rispettano la firma e il significato del confronto. Deve valere
$0\leq\rho(x)\leq M$ e la guardia $\rho(q)$ deve essere vera se e soltanto
se $\rho(x)=M$.
Con $x=M$ e $q=\mathrm{falso}$ avresti dati ben tipati e una somma fuori
limite, ma nessuna chiamata alla funzione può produrre quella coppia.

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
D_\rho(q)=V(\mathrm{vero})
\quad\Longrightarrow\quad
D_\rho(s(q,0,x+1))=D_\rho(0)=V(0).
$$

Per $x=M-1$ il confronto è falso. C4 seleziona la somma. C2 legge il
parametro, C1 legge la costante e C3 controlla la somma sui due valori.

$$
\begin{aligned}
D_\rho(q)&=V(\mathrm{falso}),\\
D_\rho(s(q,0,x+1))&=D_\rho(x+1)\\
                  &=S(M-1,1)=V(M).
\end{aligned}
$$

Per $x=M$ controlla anche le due implicazioni. La prima chiede $0=0$.
La seconda ha premessa falsa. In particolare l’espressione $x+1$ nella
formula si interpreta sugli interi matematici. Nel corpo occorre verificare
il limite della macchina soltanto sul ramo che esegue la somma.

Considera ora un ingresso qualsiasi del secondo ramo. Dalla firma hai
$0\le x\le M$ e dalla scelta hai $x\ne M$. Poiché gli interi sono discreti,
$x\le M-1$. Sommando uno ottieni $1\le x+1\le M$. Questa disuguaglianza
dimostra insieme la sicurezza della somma e l’appartenenza del valore al
tipo promesso. Per la seconda garanzia esplicita occorre inoltre identificare l’espressione
calcolata con quella indicata nella promessa. Lo fai sostituendo il valore
del ramo a `risultato`. Nell’uguaglianza rimane `x + 1 == x + 1`.

Per ricostruire la prova, concentra l’attenzione su un ramo alla volta.
Sul ramo che restituisce zero conosci l’uguaglianza $x=M$. Sul ramo che
somma uno conosci la disuguaglianza $x<M$. Se perdessi questa seconda
informazione, fra i valori da controllare per la somma tornerebbe a esserci
il massimo. È così che una condizione sul percorso diventa un’ipotesi
aritmetica della prova.

## Riconoscere tre rifiuti distinti

Riparti ogni volta dal programma originale. La posizione della prima
diagnosi aiuta a capire quale domanda sta ponendo il compilatore.

**Tipo.** Sostituisci lo zero del corpo con `falso`. Il ramo vero produce
un `Logico` e il ramo falso un `Intero64`. Manca la premessa che consente di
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
Il massimo è ancora un dato ammesso dalla firma. La somma supera il limite
proprio per quell’ingresso e produce l’errore $E$. Una verifica limitata
ai soli tipi dei rami lascerebbe passare questa modifica.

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

Per diagnosticare un errore nuovo ripeti queste tre domande nell’ordine.
I rami producono valori dello stesso tipo? Per ogni dato ammesso, le operazioni
che verranno eseguite rientrano nei limiti? Fra i risultati rappresentabili,
il programma sceglie proprio quello richiesto dal contratto?

**Controllo a mano della proposta R1.** Riprendi la seconda versione
errata con gli estremi originari. Per $x=M$ il programma che dichiara
`Intero64` su parametro e risultato supera il limite nella somma.
Dichiarando `Intero` in entrambe le posizioni in R1 ottieni invece $2^{63}$.
Questo valore viola l’intervallo di ritorno e la promessa di azzerare il
contatore. Il corpo errato sbaglia anche a zero. Per isolare la causa
all’estremo superiore restringi l’ingresso al solo $M$ conservando i limiti
di uscita. Ripeti la [scelta della base](specifica.md#come-si-sceglie-la-base-in-r1)
su ogni nodo. La [grafia eseguibile della 0.1.0](specifica.md#valori-e-rappresentazioni-nella-0-1-0)
attribuisce alla parola `Intero` il significato limitato a 64 bit.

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
