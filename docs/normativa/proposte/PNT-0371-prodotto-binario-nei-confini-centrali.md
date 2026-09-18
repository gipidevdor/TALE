---
pnt: 0371
titolo: "Prodotto binario nei confini centrali"
stato: Bozza
tipo: Standard
creata: 2026-08-17
aggiornata: 2026-08-17
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0323
  - 0363
  - 0364
  - 0369
grado: G2
---

# PNT-0371 — Prodotto binario nei confini centrali

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0371 |
| Titolo | Prodotto binario nei confini centrali |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0323, PNT-0363, PNT-0364, PNT-0369 |
| Grado | G2 |
| Stato attuativo | Candidato nell'oracolo; PNT-0372 ne propone la produzione completa nella catena Seed; non estende il canone Accettato |

## 2. Abstract

La proposta collega la coppia letterale già introdotta da PNT-0323 al prodotto
binario locale di PNT-0369. Un accesso totalizzato con indice staticamente noto
come zero o uno attraversa la TALE-0 semantica centrale e viene specializzato
in `forma_prodotto` e `componente_prodotto` nella RI generale. Non introduce
una seconda grafia, nuovi codici RIG1, ABI composta o capacità in TALE-Seed.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni sorgente pure che costruiscono una coppia letterale e ne selezionano staticamente una componente |
| Proprietà del compilatore | Un valore composto conserva tipo e struttura dal sorgente alla TALE-0 e viene specializzato nella RI già validata |
| Avvicinamento a `talec` in TALE | Alberi e risultati strutturati iniziano ad attraversare la parte anteriore senza rappresentazioni parallele |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Inventare una nuova sintassi `prodotto` | Duplica `coppia` senza aggiungere semantica; respinta |
| Rendere subito dinamico l'indice | Richiede accesso totalizzato nella RI, non la proiezione statica esistente; rinviata |
| Rendere la coppia un tipo sorgente autonomo | Richiede legami, firme e ABI composte; rinviata |
| Specializzare il sottoinsieme statico | Riusa sintassi e RI esistenti, con confine piccolo e verificabile; proposta |

## 5. Specifica / soluzione

Il profilo ammette, nelle funzioni pure del nucleo centrale:

```text
elemento(coppia(Letterale, Letterale), IndiceStatico, RipiegoLetterale)
IndiceStatico ::= '0' | '1'
```

La costruzione e l'accesso conservano la semantica pura e totale di PNT-0323.
La restrizione del profilo rende il ripiego non selezionabile; richiederlo
letterale garantisce che la specializzazione non elimini una computazione
divergente o un effetto. La TALE-0 centrale rappresenta esplicitamente:

- un `prodotto` di tipo `Prodotto[Intero,Intero]` con due componenti tipate;
- un `accesso_totalizzato` con struttura, indice, ripiego e risultato `Intero`.

L'abbassamento emette le due costanti, `forma_prodotto` e una sola
`componente_prodotto` con indice immediato. Indice non letterale, indice fuori
da `0…1` e ripiego non letterale restano sorgenti TALE valide nel profilo
PNT-0323, ma sono rifiutati da questo confine centrale più stretto.

## 6. Proprietà

Il prodotto resta immutabile, privo di identità, locale al blocco e puro. La
TALE-0 conserva il significato totalizzato; la RI usa una proiezione parziale
soltanto dopo aver provato staticamente l'indice. Non sono introdotti legami di
tipo prodotto, passaggio fra blocchi o procedure, annidamento, memoria, alias,
mutazione o una nuova forma di TALE-Seed.

## 7. Verifica

`prodotto-binario.tale` seleziona il secondo membro di `coppia(20, 42)` e
termina con 42. L'oracolo produce una TALE-0 da 507 byte, una RIG1 canonica da
80 byte e un TALO da 292 byte. Tre sorgenti fuori profilo verificano indice
dinamico, indice statico fuori dominio e ripiego non letterale. Validatore,
backend e collegatore Seed consumano la RIG1 risultante e coincidono byte per
byte con l'oracolo; il Mach-O nativo termina con 42.

## 8. Rischi e interazioni

PNT-0323 e PNT-0363/0364/0369 sono Bozze: questa proposta non ne promuove lo
stato. La restrizione statica non sostituisce l'accesso totalizzato generale e
non deve essere usata per rifiutare programmi appartenenti ad altri profili.
Questa proposta separata descrive il confine semantico; PNT-0372 ne propone la
produzione nella parte anteriore Seed passando dalla forma storica `T0D1`.

## 9. Evoluzione e compatibilità

PNT-0372 propone codici T0Z1 compatibili e la categoria di procedura RIG1,
senza cambiare le forme qui definite; PNT-0377 produce direttamente la stessa
T0Z1 dal sorgente. Un indice dinamico richiederà una
operazione RI totalizzata o un abbassamento a controllo di flusso. Legami e
firme composte richiederanno un contratto separato per ambiti, copie e ABI.

## 10. Profili

Solo coppie di due letterali `Intero`, indice letterale zero o uno e ripiego
letterale in funzioni pure senza locali. Si applicano inoltre i limiti di frame
composto di PNT-0369. Escluso dai profili stabili.

## 11. Domande aperte

1. Forma RI dell'accesso totalizzato con indice dinamico.
2. Legami locali di tipo prodotto e trasferimento fra blocchi.
3. Produzione della forma centrale composta da una parte anteriore scritta in TALE.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0323, PNT-0363, PNT-0364, PNT-0369, PNT-0377 e
questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.
