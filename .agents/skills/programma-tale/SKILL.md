---
name: programma-tale
description: Scrivi, correggi e verifica programmi .tale in italiano con talec. Usala per esempi, contratti, controesempi e dati in ingresso. Per cambiare il compilatore segui sviluppo-tale.
---

# Programmare in TALE

Nel progetto leggi prima `.agents/skills/sviluppo-tale/SKILL.md` e `AGENTS.md`.
Esegui i comandi dalla radice con Python 3.9 o successivo e Z3 nel PATH.
Se lavori altrove, individua il compilatore con `talec --aiuto` e usa i
percorsi del progetto del richiedente. Per la sola spiegazione di un
programma distingui i risultati dedotti da quelli osservati.

## Dalla richiesta al contratto

- Scegli un ingresso che distingua due letture della richiesta. Per una
  soglia prova il valore precedente, il confine e il successivo. Chiarisci
  con chi programma le ambiguità che cambiano il risultato.
- Parti dalla forma più vicina in `esempi/`. Consulta `manuale/0.1.0/lingua.md` per
  tipi e precedenze e `manuale/0.1.0/sintassi.md` per le chiamate. Per una direttiva
  `usa` mantieni il modulo accanto al sorgente anche nelle copie di prova.
- Delimita con `richiede` gli ingressi ammessi. Con `garantisce` esprimi
  il risultato osservabile. In `esempi/massimo.tale` le sole disuguaglianze
  ammetterebbero 100 per 3 e 7. La terza garanzia esclude questa risposta.
  Controlla anche i calcoli intermedi ai limiti di Intero.

Per due grandezze dipendenti usa [restanti](../../../esempi/restanti.tale).
Un parametro `letti: Intero da 0 a lunghezza` comprende gli estremi.
Con lunghezza 3 prova 0, 3 e 4. Attendi 3, 0 e un rifiuto. Cambia
la sottrazione in `letti - lunghezza`: la garanzia implicita sul ritorno
deve fallire. Per vincoli ulteriori conserva le clausole esplicite.

Per i prestiti locali parti da [prestito.tale](../../../esempi/prestito.tale).
Una vista ottenuta con `osserva` condivide le letture. Con `modifica`
riserva solo i byte da scrivere. Il primo indice è incluso e il secondo
escluso. Dopo `sposta` usa il nuovo proprietario. Per controllare la durata
su una copia cambia soltanto la lettura finale di `blocco[4]` in `uscita[0]`.
La diagnosi deve collegare la scrittura al prestito ancora vivo in quel ramo.

Per passare viste fra funzioni parti da [viste.tale](../../../esempi/viste.tale).
Scegli `Vista` per leggere e `Vista modificabile` per scrivere. Restituisci
una porzione di un parametro. Il compilatore deduce la durata anche in
`leggi(parte(fascia))`. Sposta la lettura dopo la riscrittura dello stesso byte
e controlla la diagnosi sull’ultimo uso.

Per un indice variabile parti da [finestra.tale](../../../esempi/finestra.tale).
Limita il parametro in `richiede` con due confronti diretti. Controlla gli
estremi rispetto alla vista corrente. Aumenta il massimo da 2 a 3 per vedere
quale posizione supera la fascia. Conta anche i rami fra i 64 percorsi ammessi.

Per la ricorsione reciproca parti da `esempi/andata.tale`. Dichiara
`diminuisce` sul parametro di ogni funzione e controlla anche il contratto
della privata. Per più chiamate nello stesso passo vedi `esempi/tribonacci.tale`.
Riduci di uno la soglia del caso base e verifica che la terza chiamata
produca un controesempio a n = 2.

Per una guardia ricorsiva usa il [caso con due misure](../../../manuale/0.1.0/ricorsione.md#richiami-nella-guardia-e-nel-caso-base).
Controlla 0, 1 e 2. Inverti gli operandi di `o` per esporre la chiamata
fuori dominio a zero. Anche nel caso base dimostra la discesa.

Per una delega calcolata usa `esempi/distanza.tale` o `esempi/intervallo.tale`.
Controlla prima il calcolo a 64 bit di ciascun argomento. Togliendo
`inizio >= 0 e` da distanza devi osservare il superamento dei 64 bit.
Per tre o quattro interi parti da `esempi/segmento.tale` o `esempi/cammino.tale`.
Scegli una misura non negativa che cali su ogni arco. In segmento cambia
`inizio + 1, fine, somma + 1` in `inizio, fine, somma`. La verifica deve
mostrare una misura invariata. L’originale con 1, 5 e 2 restituisce 10.

Per alternare cinque parametri e due esegui
`printf '5 100 8 2 1\n' | ./talec esempi/bilancio.tale --compila --lotto -`.
Il risultato è 125. Su una copia cambia `bilancio(restanti - 1, 0, importo, 0, 0)`
in `bilancio(restanti, 0, importo, 0, 0)`. Verifica il rifiuto per misura
ricorsiva non decrescente.

Per alternare una struttura e una variante usa `esempi/consegna.tale`.
Con `printf '42 2\n' | ./talec esempi/consegna.tale --compila --lotto -`
attendi `0 42 0 0`. Su una copia sostituisci `dato.passi - 1` con `dato.passi`
solo dentro la chiamata a `consegna`. La prova deve respingere il ritorno
a parità di misura anche quando il contratto conserva il codice.

Per combinare più risultati composti esegui
`printf '7\n' | ./talec esempi/turni.tale --compila --lotto -`. Attendi `7 49`.
Su una copia cambia soltanto `turni(giorni - 2)` in `turni(giorni)`.
Controlla la misura del terzo richiamo. Leggere due campi di `ieri` conserva
una visita, mentre scrivere due chiamate distinte ne richiede due.

Per decidere il secondo richiamo dal primo prova
`printf '1\n7\n' | ./talec esempi/gradini.tale --compila --lotto -`.
Attendi `1 2` e `7 14`. Su una copia cambia soltanto `prima.livello == 0` in
`prima.livello != 0`. La prova deve segnalare la precondizione a `n = 1`.
Con `prima.livello + 1` al posto di `prima.livello - 1` deve fallire la discesa.

Su Apple Silicon copia `esempi/gradino.tale` in una cartella temporanea.
Dalla radice esegui `./talec copia.tale --continuo` indicando il percorso della copia.
Salva una modifica e premi Invio. Una garanzia falsa deve lasciare
intatto il programma firmato in precedenza. Ctrl+D chiude il compilatore.

## Prova il contratto

Esegui `./talec esempi/gradino.tale --verifica` sostituendo il percorso
con quello del programma. Su una copia temporanea cambia un solo calcolo
lasciando fisso il contratto. Se passa, verifica prima quali risultati
ammettono le garanzie. Per esempio, cambiare 7 in 8 nel ramo centrale è ammesso.
Se per ogni indice da 6 a 17 il risultato deve essere 7, aggiungi prima del corpo

```tale
garantisce { (indice >= 6 e indice < 18) implica risultato == 7 }
```

Ripeti su entrambe le versioni. L'originale deve passare e la variante
deve produrre un controesempio con un indice fra 6 e 17. Per dominio vuoto,
prova inconclusa o errore dello strumento consulta `manuale/0.1.0/obblighi.md`
e riporta la diagnosi effettiva.

## Controlla i risultati su macOS arm64

Per un lotto termina l'ingresso e confronta le righe in ordine.

```sh
printf '5\n6\n18\n' | ./talec esempi/gradino.tale
printf '0 1\n0 0\n' | ./talec esempi/esito.tale
```

Il primo comando stampa 0, 7 e 12. Il secondo distingue il valore zero
(`0 0`) dall'assenza (`1 0`). Con una seconda riga `0 2` il lotto fallisce
con codice 1 e uscita ordinaria vuota. Leggi la diagnosi sul flusso di errore.

Per provare una singola chiamata autonoma usa `-o` con un percorso nuovo
in una cartella temporanea privata. Dopo la compilazione passa gli argomenti
al binario. Per lo stesso ingresso fuori dominio controlla il codice 65.
