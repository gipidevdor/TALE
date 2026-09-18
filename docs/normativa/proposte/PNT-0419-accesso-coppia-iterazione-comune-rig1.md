---
pnt: 0419
titolo: "Accesso totalizzato alla coppia nell'iterazione comune RIG1"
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
  - 0322
  - 0323
  - 0364
  - 0365
  - 0366
  - 0418
grado: G2
---

# PNT-0419 — Accesso totalizzato alla coppia nell'iterazione comune RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0419 |
| Titolo | Accesso totalizzato alla coppia nell'iterazione comune RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0322, PNT-0323, PNT-0364…0366, PNT-0418 |
| Grado | G2 |
| Stato attuativo | Candidato attuato e verificato; resta Bozza normativa |

## 2. Abstract

La proposta porta la coppia letterale e l'accesso totalizzato Accettati da
PNT-0323 nello stesso percorso `sorgente → T0Z1 interno → RIG1` che PNT-0418
usa per l'iterazione finita. Il ciclo visita realmente i due membri usando il
proprio indice; non viene aggiunto alcun profilo, discriminante pubblico o
percorso parallelo.

## 3. Motivazione

L'iterazione comune può attraversare un intervallo, ma non ancora una struttura
dati. Lexer, parser e compilatore richiedono invece letture indicizzate con un
comportamento fuori limite esplicito e verificabile.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Iterazioni finite che visitano una coppia letterale mediante indice calcolato e ripiego esplicito |
| Nuova proprietà del compilatore | Il confine RIG1 conserva un accesso totalizzato dinamico, senza accessi a memoria o trap |
| Avvicinamento a `talec` in TALE | Consente di visitare piccole tabelle e classificazioni, primo passo verso sequenze di unità lessicali e nodi |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo dati pubblico | Ricrea la verticale storica T0D1; respinta |
| Specializzare l'indice nel frontend | Non permette al ciclo di visitare i membri; respinta |
| Abbassare l'accesso a lettura di memoria | Introduce layout, alias e accessi fuori limite non richiesti; respinta |
| Istruzione RIG1 totalizzata con membri immediati | Conserva la coppia letterale e produce un solo Intero, con costo e validazione deterministici; adottata |

## 5. Specifica / soluzione

### 5.1 Sintassi e semantica

La grammatica comune ammette gli intrinseci PNT-0323 nelle espressioni Intero,
incluso il corpo `prosegue` di PNT-0322:

```text
lunghezza(coppia(primo, secondo))
elemento(coppia(primo, secondo), indice, ripiego)
```

I membri e il ripiego restano letterali `u16`; l'indice è un'espressione
Intero.
L'accesso restituisce il primo membro per indice zero, il secondo per indice
uno e il ripiego per ogni altro valore. `lunghezza` viene normalizzata al
letterale due, come stabilito da PNT-0323.

### 5.2 T0Z1

La forma storica T0D1 è soltanto un prodotto interno del parser riusato. Il
tag postfix `21` converge nel nodo T0Z1 `17`, che contiene un prodotto binario
letterale e i figli dimensionati indice e ripiego. L'indice può essere un
riferimento locale T0Z1 `19`, incluso l'indice del ciclo.

### 5.3 RIG1

PNT-0366 viene estesa nel candidato con una sola istruzione pura:

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 19 | `elemento_coppia_totalizzato` | destinazione `u16`, tipo Intero `u8`, primo `u16`, secondo `u16`, indice `u16`, ripiego `u16` |

I due membri e il ripiego sono immediati e fanno parte dell'istruzione.
L'indice deve essere un valore Intero già definito. La parte posteriore
confronta l'indice con zero e uno e seleziona il membro o il ripiego con
istruzioni AArch64 condizionali; non deriva indirizzi dall'indice. Conservare
il ripiego come immediato evita un valore SSA aggiuntivo e mantiene il corpo
dell'iterazione nel telaio nativo corrente di sedici valori.
Gli accessi statici con indice letterale zero o uno continuano invece a
produrre la sequenza RIG1 storica `forma_prodotto` più `proietta`: il codice
`19` non riscrive gli artefatti Accettati di PNT-0323.

### 5.4 Ingresso e compatibilità

Il comando resta `talec sorgente.tale -o programma`. La parte anteriore
scalare fa convergere i parser Accettati di iterazione e dati, conserva il
rifiuto scalare più specifico quando entrambi falliscono e produce soltanto
RIG1 o TFD1. Prima della conversione centrale riclassifica la copia interna
nel già esistente profilo scalare `V`; non amplia quindi il significato degli
ingressi storici `I` e `D`. Le API T0I1/T0D1, RIM1 e i quindici percorsi
storici conservano categorie, limiti e rifiuti precedenti.

## 6. Proprietà

- accesso totale, puro e deterministico;
- coppia e indice restano osservabili fino alla RIG1;
- nessun accesso a memoria, trap, alias o mutazione;
- il ciclo acquisisce il limite una volta e usa l'indice di ogni passo;
- nessun nuovo profilo o selettore pubblico.

Restano fuori da questo incremento coppie nominabili, vettori di lunghezza
variabile, passaggio di aggregati, memoria, prestiti e cicli annidati.

## 7. Verifica

La conformità richiede:

1. il dimostratore visita `(19, 42)` e restituisce l'ultimo membro, 42;
2. T0Z1 conserva il nodo prodotto, l'indice locale e il ripiego;
3. RIG1 contiene quattro blocchi, il ciclo PNT-0418 e il codice `19`;
4. validatore, backend Seed, TALO e collegatore accettano l'artefatto;
5. gli indici zero, uno e fuori limite producono rispettivamente primo,
   secondo e ripiego;
6. tipo, valore virtuale e troncamento del nuovo codice sono rifiutati;
7. due compilazioni producono artefatti byte-identici;
8. i cinque grafi scalari precedenti e i prodotti storici non regrediscono.

Il vettore misura 159 byte. Il percorso produce T0Z1 da 108 byte, RIG1 da 234
byte, TALO da 460 byte e Mach-O pre-firma da 20.480 byte. Dopo la compattazione
interna adottata da PNT-0420, la medesima parte anteriore scalare misura 63.407
byte e continua ad accettare al massimo 485 byte di sorgente; l'involucro
raggruppa testo e letterali in parole `u64` e la macchina Seed ne ricostruisce
i byte originali prima dell'analisi. T0Z1, RIG1 e Mach-O di questo dimostratore
restano invariati.

Impronte SHA-256 riproducibili:

- parte anteriore scalare seedbc dopo PNT-0420:
  `a54e3006c4cca01d53f028b64f9534de162a96308f3b1a4498324eea1b592185`;
- RIG1 del vettore:
  `12ff913105f1c235fb1cafa02fe3e2d80987098ce46951e0ca05cc9ebbdef523`;
- Mach-O pre-firma:
  `6d22758bfeec97077524dbc685920a14e5641b72b25423620b4368a7228513bf`.

`make verifica-ri-minima-tale` confronta parser, T0Z1, RIG1 e oracolo host;
`make prova-talec-ri-minima-vm` esegue la macchina Seed, i casi 0/1/fuori
limite, tre corruzioni RIG1, due compilazioni pre-firma e il binario nativo con
uscita 42.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Accesso fuori limite accidentale | Selezione su valori, mai indirizzamento |
| Perdita della coppia per cost folding | Membri immediati conservati nel codice RIG1 `19` |
| Superamento del frame iniziale | Ripiego immediato, un solo valore virtuale per l'accesso e controllo del limite prima dell'emissione |
| Nuova verticale mascherata | Unico ingresso scalare, T0Z1 e RIG1 condivise |

## 9. Evoluzione e compatibilità

Il passo successivo utile è rendere nominabile una struttura composta nello
stesso ambiente comune, prima di introdurre memoria o riferimenti.

## 10. Profili

Non viene definito alcun profilo.

## 11. Domande aperte

1. Rappresentazione generale di vettori e record oltre la coppia letterale.
2. Contratto di frame per strutture nominate e passate fra funzioni.

## 12. Riferimenti

- [PNT-0322](PNT-0322-iterazione-limitata-riduzione.md)
- [PNT-0323](PNT-0323-coppia-indicizzabile-totalizzata.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0418](PNT-0418-iterazione-scalare-comune-t0z1-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
