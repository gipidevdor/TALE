---
pnt: 0426
titolo: "Due prestiti immutabili nella catena comune RIG1"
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
  - 0328
  - 0364
  - 0365
  - 0366
  - 0424
  - 0425
grado: G2
---

# PNT-0426 — Due prestiti immutabili nella catena comune RIG1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0426 |
| Titolo | Due prestiti immutabili nella catena comune RIG1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005, PNT-0007, PNT-0013, PNT-0316, PNT-0328, PNT-0364…0366, PNT-0424, PNT-0425 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta fonde i due prestiti immutabili simultanei PNT-0328 nella catena
comune `TALE → T0Z1 → RIG1 → TALO → Mach-O`. Una procedura riceve due parametri
prestati, una chiamata fornisce due proprietari distinti e il backend
materializza gli indirizzi delle rispettive celle in `X0` e `X1`, nell'ordine
del sorgente. Il tipo prestato, l'operazione di accesso totalizzato e la
chiamata sono quelli già introdotti da PNT-0425; non nasce una seconda
rappresentazione. `T0B1` resta soltanto un oracolo storico di migrazione.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Una procedura può correlare due tabelle possedute e distinte senza copiarle |
| Nuova proprietà del compilatore | Ordine degli argomenti e non alias sono verificati prima della generazione macchina |
| Avvicinamento a `talec` in TALE | Analizzatori e trasformatori possono confrontare due tabelle di fase mediante una sola ausiliaria |

Il singolo prestito di PNT-0425 rende concreto il passaggio call-scoped, ma non
permette ancora a una fase del compilatore di osservare contemporaneamente una
tabella di ingresso e una tabella di riferimento. L'incremento estende il
numero di proprietari senza estendere la durata o la capacità del riferimento.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Aggiungere un profilo pubblico per due prestiti | Prolungherebbe la frammentazione storica; respinta |
| Rappresentare una coppia di indirizzi come valore | Renderebbe i riferimenti copiabili e conservabili; respinta |
| Riutilizzare tipo `7`, chiamata e accesso `25` due volte | Conserva un solo modello verificabile; adottata |
| Accettare lo stesso proprietario due volte | Violerebbe il non alias richiesto da PNT-0328; respinta |

## 5. Specifica / soluzione

### 5.1 Sorgente candidato

Si applicano sintassi, ordine e diagnosi della PNT-0328 Accettata. Una
procedura può ricevere esattamente due parametri `PrestitoVettore`, restituisce
`Intero` e osserva ciascun parametro soltanto con `lunghezza` o `elemento`.
La chiamata contiene esattamente due forme `presta(nome)` e i due nomi devono
risolvere a proprietari vivi e distinti. L'ordine sinistra-destra è conservato.

### 5.2 T0Z1 candidata

Entrambi i parametri hanno tipo `7`, già definito da PNT-0425. La firma ammessa
è quindi `[7, 7] → 1` per una procedura; la forma unaria `[7] → 1` resta
ammessa. Ogni argomento della chiamata è un riferimento locale proprietario di
tipo `6`. I due riferimenti devono nominare valori distinti. Non sono ammesse
firme miste, inoltro di parametri prestati, risultati prestati o conversioni
fuori dall'arco di chiamata. L'accesso riusa il nodo `26`.

### 5.3 RIG1 candidata

La firma `[7, 7] → 1` conserva due parametri distinti. Una chiamata diretta
soddisfa ciascun tipo formale `7` con un valore proprietario `6`; quando
entrambi i formali sono prestiti, i due identificatori proprietari devono
essere diversi. L'operazione `25`,
`elemento_prestito_immutabile_totalizzato`, resta l'unico uso ammesso per
ciascun parametro. Nessuna operazione nuova viene introdotta.

### 5.4 Stadi e ABI

La parte anteriore comune produce `T0Z1` e il trasformatore Seed separato
produce `RIG1`. Nel chiamante AArch64 l'indirizzo della prima cella proprietaria
viene materializzato in `X0`, quello della seconda in `X1`. Il chiamato salva i
due registri nei rispettivi slot e l'operazione `25` effettua la sola
indirezione ammessa. Entrambi i frame proprietari restano vivi fino al ritorno.

## 6. Proprietà

- proprietari distinti e non alias;
- ordine degli argomenti conservato da sorgente ad ABI;
- durata di entrambi i prestiti limitata alla chiamata;
- nessun indirizzo codificato in T0Z1 o RIG1;
- nessuna copia, fuga, restituzione, conservazione o inoltro;
- accesso totalizzato e lunghezza quattro;
- `T0B1` incorporata soltanto come oracolo storico;
- nessun profilo, selettore, tipo o operazione pubblica nuova.

## 7. Verifica

La verifica copre i vettori Accettati `somma-estremi.tale` e
`ordine-argomenti.tale`, confronta byte per byte percorso diretto e migrazione
`T0B1`, attraversa RIG1, TALO e Mach-O ed esegue entrambi i programmi con
stato `42`.

| Vettore | T0Z1 | RIG1 | TALO | SHA-256 Mach-O pre-firma |
| --- | ---: | ---: | ---: | --- |
| `somma-estremi.tale` | 215 | 185 | 529 | `db874d4552f75f7ccb199c3a12a5561b9e0ad57be45168fbb2e7cad99c1a6bd2` |
| `ordine-argomenti.tale` | 213 | 183 | 527 | `4fc2a4b930277ca7c3d2a04cca0e7a2aab12ef56fbc90488962075dcc6d48b4a` |

Gli artefatti Seed separati misurano 49.191 byte per la parte anteriore
scalare, 19.623 per il trasformatore T0Z1→RIG1, 58.500 per il validatore RIG1,
54.727 per la parte posteriore e 57.088 per il convertitore T0Z1. Restano tutti
sotto `FILE_CAP = 65.536`; l'ingresso scalare massimo di 485 byte produce un
involucro da 49.805 byte.

I negativi conservano le diagnosi Accettate per proprietario duplicato,
secondo `presta` omesso e descrittore compatto. Cinque mutazioni RIG1 provano
firma mista, indice del secondo parametro duplicato, proprietario duplicato,
tipo incompatibile e sorgente d'accesso illecita: oracolo e prodotto Seed le
rifiutano. La suite complessiva confronta 73 forme T0Z1, rifiuta 243 T0Z1
ostili e attraversa 18 grafi scalari nella catena comune.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il secondo indirizzo sovrascrive `X0` | L'encoder seleziona il registro dalla posizione formale |
| Alias nascosto fra gli argomenti | Parte anteriore, trasformatore e validatore rifiutano identificatori uguali |
| Il tipo `7` diventa generale | Le sole firme ammesse restano `[7] → 1` e `[7,7] → 1` di procedura |
| Crescita oltre `FILE_CAP` | Parte anteriore, trasformatore, validatore e backend restano artefatti separati |

## 9. Evoluzione e compatibilità

PNT-0328 resta il canone Accettato del comportamento. Le codifiche T0Z1/RIG1
sono candidate finché questa proposta resta Bozza e non modificano `T0B1`,
RIM1 o i prodotti Accettati. Prestiti mutabili, durate oltre la chiamata e
alias espliciti restano esclusi.

## 10. Profili

Non viene definito alcun profilo.

## 11. Riferimenti

- [PNT-0328](PNT-0328-doppio-prestito-immutabile.md)
- [PNT-0364](PNT-0364-ri-generale-a-blocchi-v1.md)
- [PNT-0365](PNT-0365-codifica-binaria-tale-zero-semantica.md)
- [PNT-0366](PNT-0366-codifica-binaria-ri-generale.md)
- [PNT-0425](PNT-0425-prestito-immutabile-catena-comune-rig1.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
