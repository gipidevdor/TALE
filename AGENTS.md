<!-- SPDX-License-Identifier: Apache-2.0 -->

# Lavorare su TALE

Per ogni incarico su TALE, anche in revisione, leggi e applica prima di
procedere la skill [sviluppo-tale](.agents/skills/sviluppo-tale/SKILL.md).
Apri il file direttamente anche se la skill manca dal catalogo. Se manca
il file, segnala il problema e applica le regole qui sotto. Prima di chiudere
un intervento di sviluppo, esegui il controllo di aggiornamento della skill.

TALE è un linguaggio di sistema compilato. Chi programma scrive in italiano
il calcolo e le proprietà che deve rispettare. La destinazione attuale è
macOS su Apple Silicon. Una modifica è utile quando permette di scrivere
più programmi, dimostrare più proprietà o ottenere prima una risposta affidabile.

**Requisito fondamentale.** Ottimizza il codice per Apple Silicon a
ogni passo verso [l’autocompilazione](manuale/0.1.0/autocompilazione.md). Applica il
[modello di esecuzione](manuale/0.1.0/unita.md).
Rendi conto di tutti i registri, verifica l’equivalenza e misura il costo.
Valuta selezioni senza salti, vettori, parallelismo, GPU e Neural Engine
secondo il calcolo. Una trasformazione con prova inconclusa blocca la firma.
Controlla i [sorgenti di avvio in TALE](manuale/0.1.0/autocompilazione.md) a ogni modifica
del lettore di costanti o del generatore di istruzioni.

**Ciclo quotidiano.** Leggi la frase ad alta voce, prova una modifica con
`./talec esempi/quadrato.tale --verifica`, poi esegui il controllo mirato.
Prima di consegnare codice esegui `make prova`. Per una modifica piccola
evita piani, nuovi moduli e documenti separati quando basta una prova.

## Ordine dei due traguardi di autonomia

1. Compilatore scritto in TALE. Prima di dichiarare l’autocompilazione, ricostruisci
   da sorgenti e confronta le immagini delle due ultime generazioni prima della firma.
2. [Riscrittura di Z3 in TALE](manuale/0.1.0/risolutore.md). Dichiara la copertura di ogni
   teoria. Pretendi una costruzione pulita senza Z3 esterno anche per compilatore,
   librerie e risolutore. Il nucleo deve ricontrollare testimoni e derivazioni.

Per il primo passo comune usa i contratti fra funzioni. Finché Z3 decide
gli obblighi, mantieni i controlli reali su esiti falsi e inconclusi.
Per ottimizzare misura l’intero intervallo dalla modifica al nuovo programma
firmato. L’obiettivo incrementale è meno di 100 ms al 95º percentile.

## Prima di intervenire

1. Leggi `git status -sb` e individua i file coinvolti, compresi quelli fuori dall’indice.
   Preserva il lavoro altrui. Usa la [mappa del progetto](manuale/0.1.0/progetto.md) per
   distinguere ciò che funziona dai requisiti ancora da soddisfare.
2. Scegli un esempio piccolo che mostri il comportamento richiesto e una sua
   variante che debba fallire. Riproduci il problema con il comando pubblico.
   Per una correzione editoriale basta controllare i passi e i collegamenti interessati.
3. Per il codice lavora su una proprietà alla volta. Se il cambiamento è ampio,
   concorda internamente le interfacce e distribuisci analisi, realizzazione e
   verifica indipendente su file distinti. Un solo responsabile integra e ripete le prove.

## Scegli il percorso più breve

Esegui i comandi dalla radice. Servono Python 3.9 o successivo e `z3` nel
`PATH`. La compilazione nativa richiede anche `/usr/bin/codesign` e macOS arm64.

| Se tocchi | Controlla prima | Prova mirata |
| --- | --- | --- |
| Lessico, grammatica, tipi | [Lingua](manuale/0.1.0/lingua.md), `tale/modello.py` | `./talec esempi/gradino.tale --verifica` e un errore localizzato |
| Contratti e lemmi | [Verifica](manuale/0.1.0/obblighi.md), `tale/dimostra.py` | `python3 -B -m unittest discover -s prove -p 'test_dimostrazioni.py'` |
| Macchina e salti | [Catena](manuale/0.1.0/catena.md), `tale/nativo.py`, `tale/riscontro.py` | `python3 -B -m unittest discover -s prove -p 'test_riscontro.py'` e un’esecuzione nativa |
| Comando, file, firma | `tale/comando.py`, `talec` | `python3 -B -m unittest discover -s prove -p 'test_tale.py'` |
| Durata di sviluppo o esecuzione | [Misure](manuale/0.1.0/prestazioni.md) | Ripeti lo stesso carico prima e dopo, a verifica equivalente |

Per le modifiche funzionali concludi con `make prova`. Se una prova nativa
viene saltata, dichiarala e ripetila su un Mac compatibile prima di attestare
l’esecuzione. Per una verifica mirata usa anche un programma nuovo, composto
con regole già presenti. Un caso speciale che riconosce l’esempio per nome,
forma completa o impronta viola il progetto.

## Una forma per ogni costrutto

Usa la [grammatica italiana](manuale/0.1.0/grammatica.md) in tutti i nuovi esempi.
La firma di riferimento è `pubblica funzione massimo(primo: Intero, secondo: Intero) restituisce Intero`.
Scrivi i requisiti, le garanzie e i lemmi in blocchi separati prima del
calcolo. L’ultima espressione dà il valore. La forma storica serve solo a
leggere sorgenti esistenti. Non mescolare le due grammatiche nello stesso file.

Per ogni forma nuova scegli un dato che distingua due letture. Con `lato`
uguale a 3, `2 * lato + 1` vale 7 e `2 * (lato + 1)` vale 8. Se due lettori
raggruppano diversamente la stessa frase, chiarisci la grammatica. Preferisci
nomi concreti e unità esplicite. Segnala come proposta ogni nuova forma finché
manca una prova pubblica di accettazione.

## Regole che proteggono la dimostrazione

- Scrivi in italiano parole del linguaggio, nomi interni nuovi, esempi,
  commenti, diagnosi e documentazione. Usa le forme del [lessico](manuale/0.1.0/lessico.md).
  Conserva nomi tecnici imposti da strumenti, formati, istruzioni macchina e licenze.
- Quando cambi una frase, precisa sintassi, tipi, ordine di valutazione,
  errore atteso e conseguenza matematica. Aggiorna nello stesso intervento
  le regole interessate, il percorso nativo quando serve, una prova positiva
  e una di rifiuto. Lascia la scelta aperta se manca una decisione sulla semantica.
- Scrivi prima la proprietà osservabile. Cerca una modifica del programma
  che dovrebbe violarla. Se viene accettata, controlla la specifica prima
  di rafforzare il risolutore. Conserva il controesempio minimo tra le prove.
- Una promessa, un passo suggerito da un agente o una risposta memorizzata
  richiedono controllo. Ogni lemma deve essere provato prima dell’uso.
  Rifiuta il dominio vuoto e il superamento dei limiti lungo i percorsi
  eseguiti. Distingui sempre controesempio, prova inconclusa ed errore dello strumento.
- Mantieni separati dimostrazione sul programma, riscontro dei byte, firma
  ed esecuzione. Per ogni nuova istruzione aggiungi un caso alterato che il
  lettore indipendente deve respingere. Evita che generatore e lettore
  condividano la stessa tabella di codifica.
- Tratta file, argomenti e risultati esterni come dati da controllare.
  Su errore preserva sorgente e destinazione precedente. Tieni separate
  le uscite temporanee. Una dipendenza nuova va motivata indicando costo,
  licenza, fiducia aggiunta e alternativa più semplice.

## Sviluppo rapido

Per una regola nuova prepara una modifica che attraversi tutto il percorso
rilevante. Parti dal calcolo più piccolo che può smentirla. Riusa la stessa
prova per la diagnosi e per prevenire regressioni. Esegui in parallelo i
controlli indipendenti, isola i file temporanei e misura i tempi senza altri
lavori concorrenti. Per diagnosticare una lentezza separa lettura, ricerca
della prova, generazione, riscontro e firma. Segui il [metodo di sviluppo](manuale/0.1.0/sviluppo.md).

Una decisione che cambia il linguaggio, una garanzia o la fiducia richiesta
va annotata nel documento competente con motivazione, conseguenza e criterio
di accettazione. La documentazione descrive esplicitamente le proposte.
Per una correzione locale basta il caso di regressione. Evita registri
paralleli, copie della grammatica e rendiconti permanenti per ogni sessione.

## Prima di concludere

Per gli avvisi di copyright e i crediti del progetto usa **TALE Contributors**
come in [NOTICE](NOTICE). Conserva le attribuzioni di terze parti.
Negli esempi di diagnostica usa percorsi relativi e dati fittizi.

Controlla la differenza complessiva, i nuovi file e `git diff --check`.
Rimuovi solo i temporanei e i prodotti rigenerabili creati dal tuo incarico
che non servono più. Mantieni sorgenti, risultati richiesti e prove utili.
Registra modifiche in Git, pubblica o riscrivi la storia solo su richiesta
esplicita. Nel resoconto indica cosa si può fare ora, comandi effettivamente
eseguiti, eventuali limiti e ipotesi residue. Se il lavoro prosegue, lascia
un singolo caso riproducibile da cui ripartire.
