---
pnt: 0444
titolo: "Dichiarazioni composte parametriche nella parte anteriore"
stato: Bozza
tipo: Standard
creata: 2026-09-10
aggiornata: 2026-09-10
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0006
  - 0007
  - 0013
  - 0316
  - 0363
  - 0365
  - 0366
  - 0405
  - 0414
  - 0416
  - 0443
grado: G2
---

# PNT-0444 — Dichiarazioni composte parametriche nella parte anteriore

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0444 |
| Titolo | Dichiarazioni composte parametriche nella parte anteriore |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-10 / 2026-09-10 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0366, PNT-0405, PNT-0414, PNT-0416, PNT-0443 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta sostituisce, per la classe composta PNT-0405, i nomi incorporati
`tenta` e `inoltra` con la lettura delle dichiarazioni effettive, la
risoluzione dei due riferimenti nullari e la costruzione parametrica dei record
T0Z1 e RIG1. Lunghezze e simboli derivano dal sorgente; tipi, indici risolti,
formati e profili restano invariati. La proposta è **Bozza** e non modifica il
canone Accettato.

## 3. Motivazione

### 3.1 Problema

PNT-0443 espone T0Z1 come confine comune, ma il riconoscitore PNT-0405 accetta
soltanto un grafo con due nomi prestabiliti. L'albero risultante non dimostra
quindi che la parte anteriore sappia leggere una dichiarazione, associare una
chiamata al simbolo dichiarato e calcolare un record di dimensione variabile.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Ridenominazioni alfabetiche della coppia produttore/inoltro nel controllo composto PNT-0405 |
| Nuova proprietà del compilatore | Dichiarazioni, riferimenti e dimensioni dei primi due record sono derivati dal sorgente |
| Avvicinamento a `talec` in TALE | Un riconoscitore chiuso viene sostituito da analisi nominale e costruzione parametrica nell'albero comune |

### 3.2 Perché nella catena degli strumenti

La corrispondenza fra dichiarazioni e chiamate determina il significato del
programma e gli indici serializzati nella rappresentazione intermedia. Non può
essere affidata al coordinatore ospite o a una convenzione sui nomi dei vettori.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `tenta`/`inoltra` | Non aggiunge capacità analitica; respinta |
| Aggiungere un altro profilo per ogni coppia di nomi | Confonde sintassi e profili e non è parametrico; respinta |
| Rinominare i simboli in nomi interni prima di T0Z1 | Perde un'osservazione sorgente utile e indebolisce la tracciabilità; respinta |
| Leggere i nomi, risolverli e conservarli nei record esistenti | Non cambia codifiche e rende verificabile l'analisi; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

La classe conserva le tre dichiarazioni in ordine PNT-0405:

1. una funzione nullaria che restituisce `RisultatoIntero` tramite
   `successo(Intero)` oppure `errore(Intero)`;
2. una funzione nullaria distinta che restituisce `RisultatoIntero` chiamando
   la prima;
3. `principale`, nullaria e di risultato `Intero`, che usa
   `recupera(se … allora successo(…) altrimenti <seconda>(), …)`.

I primi due identificatori sono sequenze non vuote di lettere ASCII, devono
essere distinti e non possono essere `principale`. Le due chiamate devono
risolvere rispettivamente la prima e la seconda dichiarazione. Un riferimento
assente produce `TALE-E-TALEC-NOME-001`; una dichiarazione duplicata produce
`TALE-E-TALEC-NOME-002`.

### 5.2 Costruzione T0Z1

La T0Z1 conserva i due identificatori senza normalizzazione. I riferimenti
sono serializzati come indici già risolti `0` e `1`. Per lunghezze nominali
`n0` e `n1`, la dimensione totale è:

```text
148 + n0 + n1 byte
```

Offset, dimensioni dei record e dimensione del documento sono derivati dalle
lunghezze; non vengono introdotti nodi o tipi T0Z1.

### 5.3 Abbassamento RIG1

Lo stadio comune `TalecRIG1ParteAnterioreDaT0Z` convalida e abbassa la nuova
istanza senza conoscere il testo sorgente. I simboli restano quelli della
T0Z1, le chiamate usano gli stessi indici e la dimensione è:

```text
313 + n0 + n1 byte
```

Il validatore e la parte posteriore RIG1 accettano le dimensioni derivate e
ricostruiscono l'istanza attesa prima di proseguire verso TALO e Mach-O.

### 5.4 Compatibilità

Il vettore storico `tenta`/`inoltra` conserva byte per byte T0Z1 da 160 byte e
RIG1 da 325 byte. Non cambiano codifica, tipo `RisultatoIntero`, comando
pubblico, TALO, Mach-O o RIM1. La scelta fra parti anteriori resta interna e
deterministica.

## 6. Proprietà

### 6.1 Proprietà garantite

- i nomi dichiarati sono conservati in T0Z1 e RIG1;
- ogni chiamata della classe è risolta contro la dichiarazione prevista prima
  dell'emissione;
- nomi duplicati o ignoti producono TFD1 specifiche e nessuna uscita parziale;
- le dimensioni sono funzione dei nomi e non di una tabella di casi;
- il vettore storico resta byte-identico;
- il coordinatore ospite non analizza nomi, tipi o espressioni.

### 6.2 Proprietà non garantite

La proposta non definisce una grammatica generale per `RisultatoIntero`, non
riordina dichiarazioni, non introduce parametri, ricorsione o un numero
arbitrario di funzioni e non rende T0Z1/RIG1 canone. Il grafo di controllo e le
forme delle espressioni restano quelli delimitati da PNT-0405.

## 7. Verifica

1. Compilare il vettore con nomi `fallisce` e `propaga` sulla macchina Seed.
2. Confrontare la T0Z1 da 163 byte con l'interprete e verificare entrambi i
   nomi nel documento.
3. Abbassare con il prodotto RIG1 comune, ottenere 328 byte, convalidarli e
   confrontarli byte per byte con l'oracolo.
4. Compilare il ramo vero e quello d'errore fino a Mach-O e osservare gli stati
   33 e 40.
5. Sostituire il riferimento alla prima funzione con un nome assente e
   duplicare la seconda dichiarazione: attendere rispettivamente
   `NOME-001` e `NOME-002`, senza prodotti parziali.
6. Rieseguire il vettore storico e ottenere ancora T0Z1/RIG1 da 160/325 byte e
   gli stati 42/30.
7. Rieseguire regressioni scalari, RIG1 ostili, Seed, terminologia e documenti.
8. Verificare che il prodotto RIG1 centrale migrato resti entro `FILE_CAP`;
   nell'attuazione candidata occupa 64.688 byte.

Collegamenti: proposta ↔ `PrefissoRisultatoCompostoParametricoF0` ↔
`DocumentoRisultatoCompostoAttraversoUnioneNomiZ0` ↔
`TalecRIG1RisultatoCompostoAttraversoUnioneDaT0Z` ↔
`risultato-composto-parametrico.tale` ↔
`strumenti/prova-talec-ri-minima-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Un riconoscitore composto copre la diagnostica di una forma scalare | La prima dichiarazione `principale` lascia prevalere il percorso scalare; prove negative comuni |
| Offset errati per nomi di lunghezza diversa | Formule uniche e confronto integrale con documento ricostruito |
| Riferimento risolto per posizione anziché per nome | Confronto esplicito con il nome dichiarato e casi negativi |
| Il prodotto migrato supera `FILE_CAP` dopo l'estensione | Risultati vuoti condivisi nell'emettitore e controllo rapido esplicito sul prodotto da 64.688 byte |
| Presentare la classe come grammatica generale | Limiti espressi nella proposta, nello stato e nella matrice |

## 9. Evoluzione e compatibilità

Il passo successivo dovrebbe riusare la stessa analisi nominale nella classe
composta PNT-0411 e spostare una sua espressione nel costruttore T0Z1 comune.
Non è richiesta migrazione per i vettori esistenti e non viene aperto un nuovo
profilo.

## 10. Profili

Non viene definito alcun profilo. La capacità è un'estensione candidata della
parte anteriore componibile e usa gli stessi T0Z1, RIG1 e comando di PNT-0443.

## 11. Domande aperte

La discussione deve stabilire se il passo successivo generalizzi prima il
numero delle dichiarazioni oppure le forme di espressione. Nessuna delle due
scelte è resa normativa da questa Bozza.

## 12. Riferimenti

- [PNT-0405](PNT-0405-risultato-composto-attraverso-unione.md)
- [PNT-0416](PNT-0416-ingresso-scalare-generale-controllo-composto-rig1.md)
- [PNT-0443](PNT-0443-confine-tale-zero-comune-parte-anteriore.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
