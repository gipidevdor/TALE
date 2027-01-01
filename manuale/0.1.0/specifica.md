<!-- SPDX-License-Identifier: Apache-2.0 -->

# Specifica del linguaggio

L’edizione 0.1.0 definisce la forma dei sorgenti TALE, le condizioni per
accettarli e il significato di una chiamata. Per sapere se una frase è
ammessa parti dalla [grammatica](grammatica.md). Per stabilire che cosa
deve valere prima e dopo il calcolo usa le regole seguenti.

## Mappa delle regole

| Oggetto | Dove si trova la regola |
| --- | --- |
| Testo, parole, numeri e nomi | [Lessico](lessico.md) e [produzioni lessicali](grammatica.md#parole-e-righe) |
| Unità di compilazione e visibilità | [Funzioni](funzioni.md) e [dipendenze](grammatica.md#file-principale-e-dipendenze) |
| Operatori, condizioni e valutazione | [Precedenze](espressioni.md#tipi-e-precedenze), [intermedi](espressioni.md#percorsi-e-limiti-degli-interi) e [rami](espressioni.md) |
| Tipi e uguaglianza | [Scalari e strutture](tipi.md), [varianti](varianti.md) e [intervalli dipendenti](grammatica.md#intervalli-dipendenti) |
| Dominio, misura, esito e lemmi | [Contratti](contratti.md), [ricorsione](ricorsione.md) e [liste e alberi](alberi.md) |
| Proprietà, inizializzazione e durata | [Memoria locale](memoria.md), [viste](viste.md) e [letture e scritture](grammatica.md#spazi-e-prestiti-locali) |
| Passi su più dati | [Ripetizioni](funzioni.md), [sequenze, scansioni e nastri](scansione.md) |
| Rappresentazione esterna | [Ingressi e lotti](esecuzione.md) e [codici di uscita](comando.md#interpretare-gli-esiti) |
| Obblighi e prove indipendenti | [Verifica](verifica.md) e [nucleo](verifica.md#ricontrollare-una-derivazione-con-il-nucleo) |

## Come collegare il sorgente alle dimostrazioni

| Domanda | Regola disponibile | Trattazione matematica |
| --- | --- | --- |
| Che tipo ha il risultato? | [Scalari, strutture e generici](tipi.md) | [Giudizi, contesti e derivazioni](fondamenti.md) |
| Che cosa cambia se una firma dipende da un dato? | [Intervalli e inclusioni](contratti.md#leggere-il-contratto-nella-firma) | [Raffinamenti e famiglie di tipi](dipendenti.md) |
| Una somma nel ramo scartato può fallire? | [Tre diagnosi da riprodurre](laboratorio.md) | [Equazioni del calcolo](teoria.md) e [riduzioni](semantica.md) |
| Quando posso riscrivere un byte? | [Durata delle viste](viste.md) | [Permessi ed esclusività](permessi.md) |
| Quale risultato si osserva sulla macchina? | [Processo e uscita](esecuzione.md) | [Modello dei segnali](elettronica.md) e [obblighi di traduzione](catena.md) |

Il modello scalare considera costanti, nomi, somme e scelte. La teoria
proposta estende il ragionamento a famiglie di tipi e oggetti di prova.
Per decidere se una firma si può scrivere oggi usa le produzioni della
[grammatica](grammatica.md) insieme ai vincoli contestuali di questa edizione.

## Come si decide se un programma è valido

1. **Lettura.** Il sorgente deve rispettare il [lessico](lessico.md) e le produzioni della forma scelta. La forma corrente e la forma storica hanno ingressi distinti nella grammatica.
2. **Nomi e tipi.** Ogni uso deve individuare una dichiarazione visibile. Ogni espressione deve avere il tipo richiesto dal contesto. Entrambi i rami di una scelta devono essere ben tipati, anche quando la condizione è costante.
3. **Dominio.** Almeno una combinazione dei parametri deve soddisfare tutti i vincoli. Si controllano gli intervalli della firma e poi i requisiti espliciti. Ogni requisito deve poter essere calcolato in sicurezza sul percorso che lo raggiunge.
4. **Calcolo.** Per ogni ingresso ammesso, ogni operazione eseguita deve essere definita. Ogni chiamata deve rispettare il dominio della funzione chiamata. Una chiamata ricorsiva deve anche giustificare la discesa. I prestiti devono consentire gli accessi compiuti su quel percorso.
5. **Risultato.** Il corpo produce il valore dichiarato. I passi di prova devono seguire dalle ipotesi disponibili e dai passi già dimostrati. Tutte le garanzie, compresi gli estremi del tipo di ritorno, devono valere per ogni ingresso ammesso.

Se la dimostrazione resta inconclusa, la compilazione si ferma.
Un [controesempio](verifica.md#leggere-la-risposta) indica invece quali dati
smentiscono un obbligo. Un errore dello strumento lascia aperta la domanda.

## Significato di una chiamata

Per una funzione scalare chiama **D** l’insieme degli ingressi ammessi dal
contratto. Per ogni ingresso **x** in D, chiama **R(x)** l’insieme dei valori
del tipo di ritorno che soddisfano insieme tutte le garanzie. Se il corpo
calcola **f(x)**, deve valere la regola

```text
per ogni x in D, f(x) appartiene a R(x)
```

D deve contenere almeno un ingresso. Un dominio vuoto farebbe passare
qualunque promessa. Se R(x) è vuoto anche per un solo ingresso ammesso,
il contratto è impossibile da soddisfare.

Ogni chiamante nel programma deve provare l’appartenenza a D prima della chiamata.
Dopo la chiamata può usare le proprietà dichiarate di R(x). Per esempio,
se una funzione promette soltanto un valore fra zero e dieci, il chiamante
può dimostrare che il doppio vale al massimo venti. Per dedurre che il
doppio vale esattamente dieci serve un’altra informazione.

## Regole di chiamata

Per verificare `f(g(x))` dimostra prima la precondizione di g. Dai al suo
esito un nome nuovo, per esempio y. Aggiungi al contesto le garanzie di g
con x al posto del parametro e y al posto di `risultato`. Usa il contesto
così ottenuto per dimostrare che f accetta y. Ripeti il passaggio per
il risultato di f. Questo procedimento spiega perché una garanzia debole
può impedire la prova del chiamante anche se il corpo della privata è corretto.

In un [gruppo ricorsivo](ricorsione.md) la promessa del richiamo è
un’ipotesi induttiva. Per applicarla devi provare anche che la misura
sia scesa rispetto a quella di partenza. Per i [dati strutturali](alberi.md)
la discesa può risultare dalla forma del dato.

## Ingressi, esito e controesempio

Salva questo programma in `residuo.tale`. I due oggetti da distinguere sono
la lunghezza complessiva e la quantità già consumata.

```tale
pubblica funzione residuo(totale: Intero da 0 a 100, usati: Intero da 0 a totale)
    restituisce Intero da 0 a totale
{ totale - usati }
```

Per 5 elementi di cui 2 già usati, il risultato è 3. Inverti i due operandi
nella sottrazione e ottieni −3. Il dominio continua ad ammettere gli stessi
dati. Cambia la conclusione della prova.

```sh
./talec residuo.tale --verifica
printf '0 0\n5 2\n5 5\n' | ./talec residuo.tale
```

| Ingresso | Esito richiesto | Regola decisiva |
| --- | --- | --- |
| `0 0` | 0 | L’intervallo puntuale contiene un elemento. |
| `5 2` | 3 | Il valore viene dal corpo della funzione. |
| `5 5` | 0 | Il limite superiore del secondo parametro è incluso. |
| `5 6` | Rifiuto all’ingresso | Il secondo parametro supera il primo. |

Salva in `invertito.tale` questa variazione. Deve fallire già durante
la verifica con una garanzia violata. Il compilatore può scegliere qualsiasi
coppia ammessa con `usati < totale` come controesempio.

```tale rifiuta: Garanzia violata
pubblica funzione residuo(totale: Intero da 0 a 100, usati: Intero da 0 a totale)
    restituisce Intero da 0 a totale
{ usati - totale }
```

Se scrivi il nome di un parametro che deve ancora essere dichiarato, il
lettore si ferma sulla firma. In questo caso il compilatore deve indicare
che l’estremo può usare solo un parametro precedente.

```tale rifiuta: parametro precedente
pubblica funzione anticipa(primo: Intero da 0 a secondo, secondo: Intero)
    restituisce Intero da 0 a primo
{ primo }
```

## Ordine di valutazione e sicurezza

Le [precedenze](grammatica.md#espressioni-e-precedenze) determinano il
raggruppamento. La condizione di `se` seleziona un solo ramo. In `A e B`
si valuta B soltanto se A è vera, in `A o B` soltanto se A è falsa,
in `A implica B` soltanto se A è vera. Un ramo escluso può contenere
un’operazione che supererebbe i limiti se venisse eseguita.

```tale
pubblica funzione avanza_se_possibile(x: Intero) restituisce Intero
    garantisce { risultato >= x }
    garantisce { risultato <= x + 1 }
{
    se x == 9223372036854775807 { x }
    altrimenti { x + 1 }
}
```

Al massimo intero la condizione è vera. Il corpo restituisce il massimo.
La seconda garanzia usa la somma matematica 9 223 372 036 854 775 808.
Con `sia prossimo = x + 1` il calcolo avviene nel ramo che usa il nome.
Per `x` al massimo puoi ancora restituire `x`. Cambia quel ramo in
`{ prossimo - 1 }`. La somma supera il limite prima della sottrazione,
anche se sulla carta le due operazioni si annullano.

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione avanza_se_possibile(x: Intero) restituisce Intero
    garantisce { risultato >= x }
    garantisce { risultato <= x + 1 }
{
    sia prossimo = x + 1
    se x == 9223372036854775807 { prossimo - 1 }
    altrimenti { prossimo }
}
```

## Regole di tipizzazione

La scrittura `Γ ⊢ e : T` significa che l’espressione e ha tipo T con i nomi
e i vincoli raccolti in Γ. La scrittura `Γ ⊨ P` significa che P vale per
tutte le assegnazioni che rispettano Γ. Queste notazioni descrivono il
controllo del sorgente.

| Forma | Condizione per accettarla | Informazione ottenuta |
| --- | --- | --- |
| `se C { A } altrimenti { B }` | C ha tipo `Logico`. I rami hanno lo stesso tipo T. | Si prova la sicurezza di A in Γ con C e di B in Γ con `non C`. La scelta ha tipo T. |
| `sia x = e` | L’espressione `e` ha tipo T e il nome x è libero per una nuova dichiarazione. | x ha tipo T nel resto del blocco. Si valutano le operazioni di `e` sul percorso di ciascun uso. |
| `Intero da minimo a massimo` | Gli estremi sono ammessi dalla [firma](grammatica.md#intervalli-dipendenti). | Un valore x appartiene al tipo quando è rappresentabile e `minimo ≤ x ≤ massimo`. |
| Chiamata privata | Gli argomenti hanno i tipi attesi. Il percorso corrente implica il requisito con gli argomenti sostituiti ai parametri. | Le garanzie della funzione valgono sul percorso della chiamata. |
| Lettura da una vista | Il prestito è vivo, l’indice è interno alla vista e il byte è inizializzato. | L’esito è un intero fra 0 e 255. |

Per dimostrare che ogni valore in `[a,b]` rientra in `[c,d]`, controlla
`Γ ⊨ ∀x. a ≤ x ≤ b ⇒ c ≤ x ≤ d`. Per estremi ordinati basta provare
`c ≤ a` e `b ≤ d`. Questa inclusione descrive gli obblighi fra firme scalari anche quando gli estremi dipendono dagli altri ingressi.
Per esempio, nelle [chiamate di indice](funzioni.md#passare-una-posizione-a-una-funzione-privata) la posizione massima
è la lunghezza, già delimitata a 1024. La privata accetta quindi tutte
le posizioni che le possono arrivare.

Per una scrittura serve anche il permesso esclusivo sul byte. L’inclusione
aritmetica fra gli intervalli da sola lascia aperta la questione della
[durata delle viste](viste.md). La prova della sicurezza della memoria
deve giustificare ogni accesso anche se il valore scritto viene poi scartato.

## Dalla regola al programma

La proposta di [sistema assiomatico](teoria.md)
descrive il valore di una scelta. La proposta di [semantica operazionale](semantica.md)
descrive i passi che portano a quel valore. Le due descrizioni riguardano
un nucleo di costanti, variabili, somme e scelte. Per tradurre la notazione
matematica `s(q,u,v)` in TALE scrivi `se q { u } altrimenti { v }`.

```tale
pubblica funzione passo(x: Intero da 0 a 6) restituisce Intero da 1 a 7
{
    se x <= 6 { x + 1 } altrimenti { 9223372036854775807 + 1 }
}
```

Per `x = 6` la condizione vale `vero`. Il passo successivo seleziona
`x + 1` e la somma dà 7. Il contratto rende irraggiungibile il secondo
ramo per ogni ingresso ammesso. Sostituisci `<=` con `<` e l’ingresso 6
rende osservabile il superamento dei 64 bit.

```tale rifiuta: Superamento dei 64 bit nel calcolo del risultato
pubblica funzione passo(x: Intero da 0 a 6) restituisce Intero da 1 a 7
{
    se x < 6 { x + 1 } altrimenti { 9223372036854775807 + 1 }
}
```

La prova di preservazione nelle proposte riguarda le macchine astratte.
Per il programma tradotto su Apple Silicon il compilatore esegue i
[controlli sul codice generato](verifica.md#distinguere-il-piano-di-macchina).

## Come ripetere i controlli

Dalla radice del progetto, dopo aver preparato le dipendenze del manuale,
esegui il controllo degli esempi e quello dei collegamenti.

```sh
build/venv-manuale/bin/python -B manuale/verifica.py
build/venv-manuale/bin/python -B manuale/genera.py
```

Per preparare l’ambiente consulta le [istruzioni di composizione](sviluppo.md#comporre-il-manuale).
Il primo comando passa i moduli completi dell’edizione corrente a `talec`,
controlla la causa del rifiuto per le varianti errate e cerca riferimenti
a produzioni mancanti nella grammatica. I frammenti di un corpo richiedono
la funzione in cui compaiono. Il secondo comando verifica pagine e destinazioni
interne, inclusi i collegamenti alle sezioni.

## Confini della specifica

La regola aritmetica sui 64 bit vale per il valore di ciascuna operazione
eseguita. La profondità massima ammessa dal lettore e la dimensione della
pila disponibile dipendono dal compilatore e dalla piattaforma.
Il [comando](comando.md) distingue verifica, interpretazione e traduzione
nativa. La forma delle richieste binarie è descritta nei capitoli su
[ingressi e lotti](esecuzione.md) e [scansioni](scansione.md).

Per segnalare una divergenza indica la sezione, il sorgente minimo e il
risultato effettivo. Accompagna il caso accettato con la singola variazione
che deve cambiare esito. Le [note dell’edizione](edizione.md) descrivono
come registrare una correzione e come citare una regola.
