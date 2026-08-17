---
pnt: 0360
titolo: "Calcolo funzionale intero con ricorsione disciplinata"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-17
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0003
  - 0005
  - 0013
  - 0318
  - 0321
  - 0350
  - 0359
grado: G2
---

# PNT-0360 — Calcolo funzionale intero con ricorsione disciplinata

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0360 |
| Titolo | Calcolo funzionale intero con ricorsione disciplinata |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-17 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, 0003, 0005, 0013, 0318, 0321, 0350, 0359 |
| Grado | G2 |
| Stato attuativo | Oracolo nativo completo; prodotto Seed con componenti ricorsive funzionali, su `n meno 1`, composte mediante catene di somme o prodotti scalari |

## 2. Abstract

La proposta introduce il primo calcolo funzionale ricorsivo del candidato
TALE: funzioni intere immutabili, confronto di uguaglianza, diramazione che
esegue un solo ramo, sottrazione controllata e ricorsione su una misura
strettamente decrescente. Il dimostratore `fibonacci(10)` deve produrre 55
attraversando almeno TALE-0, AArch64, TALO, collegamento, Mach-O ed esecuzione
nativa senza sostituire le chiamate con un risultato anticipato. Le successive
PNT-0363 e PNT-0364 propongono i confini centrali TALE-0 e RI attraversati
dall'oracolo; il trasferimento nel prodotto resta separato.

## 3. Motivazione

PNT-0318 propone chiamate ma rifiuta la ricorsione. PNT-0320 valuta entrambi i
valori candidati e non può proteggere un caso base ricorsivo. PNT-0321 contiene
invece una diramazione non stretta già candidata. La nuova proprietà è la
composizione verificata di chiamata, diminuzione e scelta del solo ramo utile.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni definite mediante casi base e sottoproblemi decrescenti |
| Proprietà semantica | Terminazione del profilo chiuso mediante misura naturale strettamente decrescente |
| Parte nuova della catena | Validazione del grafo ricorsivo, sottrazione in TALE-0/RIM1 e chiamate AArch64 all'indietro |
| Evidenza | `fibonacci(10) = 55`, vettori negativi, byte deterministici ed esecuzione nativa |
| Avvicinamento all'autocompilazione | Rende esprimibili visite ricorsive di strutture finite e trasformazioni del compilatore |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Calcolo anticipato del risultato | Non esercita chiamate né quadri di attivazione; respinto |
| Iterazione con accumulatore | Non dimostra il calcolo funzionale ricorsivo; respinta |
| Selezione PNT-0320 | Valuta il ramo ricorsivo anche nel caso base; respinta |
| Ricorsione generale senza prova | Non garantisce risorse né terminazione; rinviata |
| Ricorsione su misura decrescente | Minima proprietà verificabile; proposta |

## 5. Specifica / soluzione

### 5.1 Semantica indipendente dalla sintassi

Una funzione del profilo è pura, possiede un solo parametro `Intero` nel
dominio `0…65535` e restituisce `Intero`. Il corpo distingue un caso base da un
ramo ricorsivo; viene valutato esattamente un ramo. Sono ammesse somma,
sotto il profilo PNT-0367 anche moltiplicazione,
sottrazione, confronto di uguaglianza e chiamata.

La sintassi italiana definitiva di `funzione`, della dichiarazione di dialetto
e della corrispondenza strutturale resta fuori da questa proposta. Il candidato
può riusare temporaneamente la forma `procedura` di PNT-0318 e il controllo di
PNT-0321 senza attribuire loro un nuovo significato retroattivo.

### 5.2 Sottrazione

`a meno b` è definita soltanto quando `a ≥ b`; non satura e non effettua
riavvolgimento. Il compilatore rifiuta ogni sottrazione per la quale il profilo
non dimostra il vincolo. Nel ramo ricorsivo la prova deriva dal caso base e
dalla costante sottratta.

### 5.3 Ricorsione disciplinata

Il grafo ricorsivo iniziale può contenere ricorsione diretta o mutua. Ogni arco
interno a una componente ricorsiva deve passare come misura `n meno k`, dove
`n` è il parametro della funzione chiamante e `k` è un letterale positivo.
Il ramo base deve coprire i valori per cui la sottrazione non sarebbe definita.
Il candidato iniziale, che riconosce soltanto il caso base `n uguale 0`,
ammette quindi esclusivamente `k = 1`; valori maggiori richiedono una prova di
copertura più espressiva e vengono rifiutati.

Il verificatore rifiuta arco non decrescente, misura diversa dal parametro,
sottrazione nulla, chiamata ricorsiva nel caso base e componente priva di caso
base. Il profilo chiuso limita inoltre ingresso e profondità affinché risultato
e risorse appartengano al contratto dichiarato.

### 5.4 TALE-0 e RI

La forma di migrazione `T0K1` distingue nel prodotto le dichiarazioni funzione.
Il suo profilo ricorsivo prevede di estendere i record tipizzati di controllo con:

| Codice | Operazione | Effetto tipato |
| ---: | --- | --- |
| 33 | sottrazione controllata | consuma due `Intero`, produce `Intero` se la prova esclude il sottopasso |
| 34 | prodotto (profilo PNT-0367) | consuma due `Intero`, produce `Intero` |

Il controllo conserva l'operazione 17 di uguaglianza e la diramazione 19. Le
chiamate restano operazione 12: la ricorsione è una proprietà verificata del
grafo, non una nuova istruzione.

L'uscita osservabile usa la TALE-0 semantica di PNT-0363 e la codifica `T0Z1`
di PNT-0365. `T0K1` è soltanto il ponte interno già attuato per la categoria
funzione: il codice 33 è attuato nel prodotto sia fra letterali sia, nel primo
profilo ricorsivo, sull'argomento `n meno 1` della chiamata nel ramo
protetto da `n uguale 0`; il risultato ricorsivo può inoltre partecipare a una
catena di somme o prodotti con letterali e parametro. Il prodotto riconosce componenti
cicliche funzionali di cardinalità finita: ogni corpo contiene al massimo due
destinazioni interne, raggiunte da chiamate protette e decrescenti, e ciascun
cammino deve poter tornare alla funzione d'origine.
Rifiuta sottrazione nulla, più di due destinazioni, arco
non decrescente, ricorsione nel caso base e chiamate in avanti estranee alla
componente; grafi con tre o più destinazioni per corpo o prove più generali restano non attuati. Un
eventuale profilo RIM1 10 resta un'alternativa non attuata.

### 5.5 Convenzione AArch64

Il parametro entra in `X0` ed è preservato nel quadro corrente. Ogni chiamata
crea un nuovo quadro, salva collegamento e registri preservati, dispone
l'argomento diminuito in `X0` e riceve il risultato in `X0`. La sottrazione usa
un'istruzione AArch64 reale. Una chiamata a una procedura precedente produce
un `BL` con spostamento negativo validato.

## 6. Proprietà

Il profilo garantisce purezza, determinismo, esecuzione di un solo ramo,
sottrazione definita, diminuzione ricorsiva, quadri distinti e risultato
riproducibile. Non garantisce ricorsione generale, ottimizzazione della coda,
funzioni come valori, chiusure, tipi algebraici o corrispondenza strutturale.

## 7. Verifica

### 7.1 Evidenza attuale dell'oracolo

1. Il vettore `fibonacci(10)` restituisce 55.
2. La forma testuale `TALE-0-funzionale-ricorsivo-v1` è riproducibile.
3. AArch64 contiene sottrazione reale, diramazioni, `BL` all'indietro e `RET`.
4. TALO è validato prima del collegamento.
5. Il Mach-O pre-firma viene firmato localmente ed eseguito su Apple Silicon.
6. Cinque negativi coprono arco non decrescente, sottrazione nulla o troppo
   ampia per il caso base, caso base ricorsivo e sottrazione non provata.
7. Il corpus preesistente continua a superare la stessa verifica.

### 7.2 Evidenza attuale del prodotto candidato

1. Le codifiche binarie `T0Z1` e `RIG1` coincidono byte per byte con l'oracolo.
2. La parte anteriore Seed produce il confine serializzato senza sorgente
   incorporato nell'involucro.
3. La parte posteriore Seed valida e consuma direttamente la RI generale.
4. I negativi coprono ciclo privo di base, forme troncate, operazioni fuori
   profilo, semantica e risorse ai confini binari.
5. Fibonacci 55 e fattoriale 120 attraversano stadi separati sulla macchina Seed.

## 8. Rischi e interazioni

| Rischio / interazione | Mitigazione |
| --- | --- |
| Confondere procedura candidata e funzione pura definitiva | Sintassi rinviata; proprietà esplicitata nel profilo |
| Accettare ricorsione divergente | Misura decrescente verificata su ogni arco della componente |
| Nascondere il risultato nel compilatore | Ispezione AArch64 e prova nativa con chiamate reali |
| Trattare RIM1 come RI definitiva | Profilo additivo e limitato al dimostratore |
| Promuovere le dipendenze Bozza | Stato ripetuto in indice, matrice ed evidenze |

## 9. Evoluzione e compatibilità

La TALE-0 semantica e la RI generale proposte successivamente sono additive e
non cambiano le forme storiche né RIM1. Dopo questo incremento il percorso
funzionale prosegue con funzioni come valori, chiusure, tipi prodotto e somma,
corrispondenza strutturale ed effetti espliciti, prima della normazione della
mutazione generale.

## 10. Profili

Profilo candidato funzionale puro, chiuso, AArch64/Mach-O e privo di effetti;
escluso dal canone finché la proposta resta Bozza.

## 11. Domande aperte

1. Sintassi definitiva della funzione pura e della dichiarazione di dialetto.
2. Forma generale delle prove di terminazione oltre una singola misura intera.
3. Limiti di risorsa richiesti dal futuro dialetto ad alta integrità.

## 12. Riferimenti

PNT-0001 §§16–30, 40–42, 48–52; PNT-0318, PNT-0321 e PNT-0350;
PNT-0359, PNT-0361, PNT-0362, PNT-0363 e PNT-0364 (Bozze);
`docs/progetto/SCALA-AUTOSUFFICIENZA.md`;
`docs/agentic/policy-evidenze.md`.
