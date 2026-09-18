---
pnt: 0420
titolo: "Vettore nominabile nell'ingresso scalare RIG1"
stato: Bozza
tipo: Standard
creata: 2026-09-01
aggiornata: 2026-09-01
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0005
  - 0007
  - 0013
  - 0316
  - 0324
  - 0364
  - 0365
  - 0366
  - 0373
  - 0419
grado: G2
---

# PNT-0420 — Vettore nominabile nell'ingresso scalare RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0420 |
| Titolo | Vettore nominabile nell'ingresso scalare RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0324, PNT-0364…0366, PNT-0373, PNT-0419 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato; resta Bozza normativa |

## 2. Abstract

La proposta porta il vettore immutabile nominabile Accettato da PNT-0324 nello
stesso ingresso scalare `TALE → T0Z1 interno → RIG1` delle PNT-0416…0419. Il
primo sottoinsieme è il vettore binario letterale con accesso statico già
normalizzato da PNT-0373: il nome viene risolto nel prodotto Seed e non viene
esposto alcun profilo, selettore o formato storico al comando pubblico.

## 3. Motivazione

Il percorso comune sa visitare una coppia incorporata, ma il programmatore
deve ancora ripeterla a ogni uso. PNT-0324 possiede già la sintassi e la
semantica necessarie; mantenerla soltanto nella verticale storica T0A1 non
avvicina il compilatore alla risoluzione generale dei nomi composti.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Funzioni con un vettore binario locale, immutabile e nominabile, letto mediante accesso totalizzato statico |
| Nuova proprietà del compilatore | L'ingresso comune risolve un nome composto e lo normalizza nella medesima T0Z1/RIG1 dei grafi scalari |
| Avvicinamento a `talec` in TALE | Unifica il primo legame non scalare senza richiedere al coordinatore di scegliere T0A1 |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo vettore pubblico | Ripristina la selezione esterna già eliminata; respinta |
| Definire una nuova sintassi per la coppia nominata | Duplica PNT-0324; respinta |
| Portare subito vettori da uno a tre elementi e indice dinamico | Richiede un ambiente RIG1 composto generale; rinviata al passo successivo |
| Fondere prima il sottoinsieme binario già rappresentabile | Riusa norma, parser, T0Z1 e RIG1 esistenti; adottata |

## 5. Specifica / soluzione

### 5.1 Sorgente

Il comando pubblico accetta, senza opzioni aggiuntive, il sottoinsieme PNT-0324:

```text
funzione principale() restituisce Intero.
sia dati: Vettore = vettore(19, 42).
restituisce elemento(dati, 1, 0).
```

Il vettore contiene esattamente due letterali `u16`; l'indice statico è zero o
uno e il ripiego è un letterale `u16`. Le altre forme PNT-0324 continuano a
essere disponibili nel prodotto Accettato storico, ma non sono dichiarate
parte di questo candidato comune.

### 5.2 Convergenza interna

La parte anteriore prova in ordine la grammatica scalare, gli intrinseci della
coppia e il vettore nominabile. Solo l'ultima forma valida viene passata alla
conversione centrale; un errore dell'aggregato prevale sullo scalare soltanto
quando il parser è avanzato oltre il punto raggiunto dalla grammatica base.

T0A1 resta un dettaglio interno del parser Accettato. La conversione PNT-0373
risolve il nome e produce T0Z1 da 76 byte con un prodotto binario e una
proiezione. RIG1 usa esclusivamente `costante`, `forma_prodotto`,
`componente_prodotto` e `restituisci`; non cambia la codifica PNT-0366.

### 5.3 Compatibilità

Le API storiche T0A1, il descrittore PNT-0324, RIM1 `0…9` e i sei grafi
scalari anteriori restano invariati; questo incremento aggiunge il settimo.
Il comando continua a rifiutare
`--profilo`. Il nome composto è risolto nella parte anteriore e non possiede
ancora identità a esecuzione nella RIG1.

### 5.4 Compattazione dell'involucro

La materializzazione seedbc raggruppa anche i letterali `Elenco[Byte]` noti in
parole `u64` e li ricostruisce mediante `Pack64F0`, già parte del prodotto
TALE-Seed. È una modifica interna non osservabile: testo, diagnostiche, T0Z1,
RIG1 e Mach-O restano byte-identici rispetto alla materializzazione elemento
per elemento. La soglia sorgente resta 485 byte.

## 6. Proprietà

- nessun nuovo profilo, formato, opcode o selettore pubblico;
- nome locale risolto dal prodotto Seed, non dallo strumento ospitante;
- vettore immutabile e accesso totalizzato ereditati da PNT-0324;
- prodotti Accettati storici byte-identici;
- artefatti deterministici prima della firma.

Restano fuori dall'incremento il riuso multiplo del nome in T0Z1, l'indice
dinamico, vettori di uno o tre elementi, passaggio fra funzioni, memoria e
riferimenti.

## 7. Verifica

Il vettore positivo misura 113 byte e produce T0Z1 da 76 byte, RIG1 da 80
byte, TALO da 292 byte e Mach-O pre-firma da 20.480 byte con uscita 42. La
RIG1 contiene due costanti, una costruzione di prodotto, una proiezione di
indice uno e il ritorno. Un vettore da quattro membri produce TFD1 e nessuna
uscita parziale.

L'artefatto di riferimento della parte anteriore scalare misura 63.407 byte.
Il sorgente storico da 483 byte produce un involucro da 64.013 byte, con 1.523
byte liberi prima di `FILE_CAP`; il limite dichiarato resta 485 byte.

Impronte SHA-256 riproducibili:

- parte anteriore scalare seedbc:
  `a54e3006c4cca01d53f028b64f9534de162a96308f3b1a4498324eea1b592185`;
- RIG1 del vettore:
  `74414ee9942bb538e6f773f937e041dadea40fc25d543c9167b666f7f0e787a4`;
- Mach-O pre-firma:
  `af4aca7b3af3b44934f39d8925cfcbcfeca870b29618712206226e286ef28bc3`.

Al checkpoint PNT-0420 `make prova-talec-ri-minima-vm` ha confrontato prodotto
Seed e oracolo, verificato il round-trip RIG1 e l'equivalenza fra involucri con
letterali compatti ed elementari. Dopo l'incremento PNT-0421 il riferimento
elementare non entra più in `FILE_CAP`: la prova corrente misura che la
compattazione riduce l'involucro, confronta la RIG1 compatta con l'oracolo e
continua a eseguire il comando pubblico e il Mach-O nativo. Le verifiche
aggregate coprono i quindici ingressi storici e tutti gli otto grafi scalari.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare il sottoinsieme binario per PNT-0324 completa | Confini positivi e negativi espliciti |
| Perdere la natura nominabile | Prova sorgente obbligatoria; risoluzione del nome nel prodotto Seed |
| Reintrodurre T0A1 nel comando | T0A1 resta incorporata; uscita osservabile soltanto T0Z1/RIG1 |
| Riduzione seedbc non equivalente | Confronto di RI, diagnostiche e Mach-O prima e dopo la materializzazione |

## 9. Evoluzione e compatibilità

PNT-0421 conserva ora il legame composto in T0Z1 e RIG1 e visita il vettore
nominato con l'indice di PNT-0418. Il prossimo incremento utile amplia il
descrittore da uno a tre elementi, poi porta il passaggio per valore PNT-0325
nella stessa RI.

## 10. Profili

Non viene definito alcun profilo.

## 11. Domande aperte

1. Rappresentazione RIG1 del descrittore da tre elementi senza dipendenza dal
   layout macchina storico.
2. Contratto del legame composto nei blocchi e nelle unioni.

## 12. Riferimenti

- [PNT-0324](PNT-0324-vettore-immutabile-nominabile.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0373](PNT-0373-prodotto-nominato-nei-confini-centrali.md)
- [PNT-0419](PNT-0419-accesso-coppia-iterazione-comune-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
