---
pnt: 0451
titolo: "Due legami locali dipendenti negli osservatori"
stato: Bozza
tipo: Standard
creata: 2026-09-11
aggiornata: 2026-09-11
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
  - 0319
  - 0363
  - 0365
  - 0366
  - 0411
  - 0414
  - 0416
  - 0443
  - 0445
  - 0446
  - 0447
  - 0449
  - 0450
grado: G2
---

# PNT-0451 — Due legami locali dipendenti negli osservatori

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0451 |
| Titolo | Due legami locali dipendenti negli osservatori |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0447, PNT-0449, PNT-0450 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta estende il legame locale PNT-0450 fino a due legami immutabili
`Intero` ordinati in ciascun osservatore nullario PNT-0411. Il secondo
inizializzatore vede il primo e deve dipenderne; il corpo vede entrambi e deve
leggere il secondo. T0Z1 annida i nodi di legame con indici zero e uno, mentre
RIG1 elimina i nomi conservando ordine, dominanza e singola valutazione nel
grafo ad assegnazione singola statica. Firme, tipi, ABI, codifiche e profili
pubblici restano invariati. La proposta è **Bozza** e non modifica il canone
Accettato.

## 3. Motivazione

Un solo valore intermedio prova il riuso, ma non prova la dipendenza fra
dichiarazioni successive. Uno stadio del compilatore deve poter calcolare un
dato, derivarne un secondo e usare quest'ultimo senza duplicazioni o riferimenti
in avanti. La semantica necessaria è già Accettata in PNT-0319; questo incremento
la applica alla più piccola classe composta che dispone di analisi, TALE-0 e
abbassamento comuni.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Osservatori nullari con due risultati intermedi `Intero`, il secondo derivato dal primo |
| Nuova proprietà del compilatore | La parte anteriore costruisce ambienti lessicali incrementali e l'abbassatore conserva una catena di dipendenze dominante nel DAG RIG1 |
| Avvicinamento a `talec` in TALE | Uno stadio può nominare una misura, derivarne una seconda e usare il valore derivato come risultato osservabile |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Appiattire i due inizializzatori in un'unica espressione | Non prova ambienti incrementali né identità dei valori; respinta |
| Consentire due legami indipendenti | Non aggiunge una relazione di dominanza concreta; respinta |
| Rendere subito illimitata la sequenza dei locali | Introduce un contratto di risorse non necessario; rinviata |
| Riutilizzare parser, ambiente e nodi PNT-0450 con un secondo indice | Minima estensione semantica verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

Oltre alle forme PNT-0450, ciascun osservatore può usare:

```tale
funzione osserva() restituisce Intero.
sia primo: Intero = inizializzatore_puro.
sia secondo: Intero = espressione_del_primo.
restituisce espressione_dei_due.
```

`inizializzatore_puro` è analizzato in ambiente vuoto. Il secondo
inizializzatore vede soltanto `primo` e deve leggerlo almeno una volta. Il corpo
vede entrambi i nomi e deve leggere `secondo` almeno una volta. I nomi devono
essere distinti. Sono rifiutati autoreferenzialità, riferimenti in avanti,
secondo legame indipendente, terzo legame e ultimo legame inutilizzato.

La sottrazione conserva il dominio naturale già applicato da PNT-0449: una
sottrazione statica negativa è rifiutata prima dell'emissione.

### 5.2 Costruzione T0Z1

La forma usa esclusivamente le codifiche esistenti:

- il legame esterno ha indice 0 e contiene il primo inizializzatore;
- il legame interno ha indice 1 e contiene il secondo inizializzatore;
- i riferimenti `[19, 1, 2, indice]` possono usare l'indice 0 nel secondo
  inizializzatore e gli indici 0 o 1 nel corpo finale.

Il validatore ricorsivo riceve la cardinalità dell'ambiente, impone indici
densi e verifica separatamente inizializzatore e continuazione. La dipendenza
del secondo dal primo e la vitalità del secondo nel corpo sono obbligatorie.
Le forme con zero o un locale conservano i byte registrati da PNT-0449 e
PNT-0450.

### 5.3 Abbassamento RIG1

`AbbassaLegameInteroRIG0` visita i legami in ordine lessicale. Ogni
inizializzatore viene abbassato una sola volta; il valore virtuale prodotto è
aggiunto all'ambiente prima della continuazione. I riferimenti riusano quel
valore e non emettono nuove istruzioni. Il risultato è un DAG con destinazioni
dense, usi dominati e nessuna definizione morta.

L'istanza positiva produce:

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 647 byte | `bd90ae1793bd41905606a575fa6e7cb8a62905260c1ebfc598a9588f8ae945e5` |
| RIG1 | 826 byte | `f14e2c3b3886c1bc6a5efd8e46ae69f080be7c22b20672cfbd98f20b02f4b70c` |
| TALO | 1.316 byte | `128eaa7980473f4c8aa26e432863e198e2c55f300488eb8f1181465242915726` |

Nel primo osservatore `base` vale 3, `doppio` riusa due volte il medesimo
valore virtuale e il corpo produce 7. Nel secondo `scarto` vale 2,
`identita` ne deriva 2 e il corpo lo restituisce. La composizione mantiene
l'uscita nativa 42.

### 5.4 Compatibilità

Restano byte-identici il prodotto PNT-0449 da 567/818 byte e quello PNT-0450
da 599/812 byte, insieme alle istanze storiche senza aritmetica componibile.
RIM1, TALI, TALO modulare e TALP non cambiano.

## 6. Proprietà

### 6.1 Proprietà garantite

- l'ambiente cresce soltanto dopo la validazione dell'inizializzatore corrente;
- il primo locale domina ogni uso nel secondo inizializzatore e nel corpo;
- il secondo locale domina il proprio uso nel corpo e non può essere morto;
- ciascun inizializzatore viene valutato una volta, anche con riuso multiplo;
- un riferimento futuro, duplicato o fuori ambito è rifiutato deterministicamente;
- T0Z1 e RIG1 ostili sono rifiutate prima dell'interpretazione o del collegamento;
- i prodotti precedenti restano byte-identici e il comando pubblico termina 42;
- il coordinatore ospite non analizza né costruisce i legami.

### 6.2 Proprietà non garantite

La proposta non introduce un terzo locale, ombreggiamento, assegnazione,
parametri negli osservatori, condizioni, cicli o strutture dati. Non amplia i
limiti generali PNT-0319 e non consolida T0Z1/RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-due-legami-dipendenti.tale`](../vettori/nucleo-semantico/osservazioni-fase-due-legami-dipendenti.tale)
   sulla macchina Seed e confrontare T0Z1/RIG1 con dimensioni e impronte del
   §5.3.
2. Convalidare separatamente T0Z1 e RIG1, produrre TALO e Mach-O e attendere
   uscita 42.
3. Verificare nel primo grafo che il valore di `base` alimenti entrambi gli
   operandi del calcolo di `doppio` e che il corpo usi il valore di `doppio`.
4. Rifiutare sei sorgenti: secondo legame indipendente, autoreferenziale,
   duplicato, inutilizzato, terzo legame e riferimento in avanti.
5. Rifiutare T0Z1 con indice del secondo legame non denso o con il suo
   inizializzatore riferito all'indice futuro 1.
6. Rieseguire regressioni PNT-0449/0450, RIM1, T0Z1/RIG1, macchina Seed,
   comando pubblico, documentazione e terminologia.
7. Verificare `FILE_CAP`: la parte anteriore componibile misura 52.059 byte,
   contiene 103 procedure e ha SHA-256
   `8df400bb4e788d81715f2585d5067dd17fbd8f600e65d0d007541836d19dec87`;
   il validatore RIG1 misura 61.574 byte, contiene 107 procedure e ha SHA-256
   `f4e2e786c9abd1c3e4ff52e38da403d46cb1d58283557ef8c9037078d84145b5`;
   la parte posteriore RIG1 misura 57.801 byte, contiene 130 procedure e ha
   SHA-256
   `8ff2651ba827b5890f19c8241b8dd6b7b63bb5bfbd42238b0bb76130a8bcdcc3`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Il secondo inizializzatore legge se stesso o un nome futuro | Ambiente limitato al solo indice 0 durante la sua analisi |
| Perdita dell'ordine nell'annidamento T0Z1 | Legami raccolti in ordine e avvolti dal più interno al più esterno |
| Duplicazione o eliminazione errata in RIG1 | Ambiente SSA e controllo di raggiungibilità di tutte le definizioni |
| Accettazione di indici ostili | Cardinalità e densità verificate ricorsivamente prima dell'abbassamento |
| Regressione delle forme precedenti | Confronti esatti di dimensioni e SHA-256 |
| Superamento di `FILE_CAP` | Golden rigenerati e dimensioni verificate automaticamente |

## 9. Evoluzione e compatibilità

Il passo successivo utile può sostituire il limite chiuso con una sequenza
parametrica soltanto insieme a un contratto di risorse esplicito, oppure portare
lo stesso ambiente negli osservatori con parametri quando una classe concreta
del compilatore lo richiederà. Ogni ampliamento osservabile richiede una nuova
proposta.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La classe continua a
essere riconosciuta dalla parte anteriore componibile senza discriminanti.

## 11. Sicurezza e determinismo

Sorgente, T0Z1 e RIG1 sono ingressi non fidati. Lunghezze, nomi, indici, tipi e
operandi sono convalidati prima dell'accesso. La ricorsione riduce strettamente
gli intervalli e ogni uso RIG1 deve riferire una definizione precedente. A
parità di sorgente, T0Z1, RIG1, TALO e Mach-O pre-firma sono deterministici.

## 12. Stato attuativo

La candidata è attuata nella parte anteriore Seed componibile, nel validatore,
nell'abbassatore RIG1, negli oracoli ospiti, nei golden e nelle prove
differenziali, di macchina e del comando pubblico. Lo stato **Bozza** rimane
invariato: accettazione e consolidamento richiedono il processo PNT-0000.
