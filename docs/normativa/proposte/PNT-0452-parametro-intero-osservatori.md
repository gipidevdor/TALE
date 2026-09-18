---
pnt: 0452
titolo: "Parametro Intero negli osservatori con ambiente locale"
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
  - 0451
grado: G2
---

# PNT-0452 — Parametro Intero negli osservatori con ambiente locale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0452 |
| Titolo | Parametro Intero negli osservatori con ambiente locale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0447, PNT-0449…0451 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta consente a ciascuno dei due osservatori PNT-0411 di ricevere zero
o un parametro `Intero`. Il parametro entra nell'ambiente lessicale prima dei
legami locali PNT-0450/0451, attraversa T0Z1 come riferimento risolto e viene
caricato una volta nel DAG RIG1. `principale` passa un letterale alla chiamata
unaria; l'abbassatore riusa un valore SSA equivalente già disponibile quando
questo evita una duplicazione. Tipi, formati, ABI e profili pubblici restano
invariati. La proposta è **Bozza** e non modifica il canone Accettato.

## 3. Motivazione

Gli osservatori nullari dimostrano calcoli locali chiusi, ma non ancora una
fase che riceve un dato d'ingresso e ne deriva misure nominate. Un parametro
scalare è la minima estensione che collega firma, ambiente, chiamata e corpi
con due legami senza introdurre memoria, mutazione o un nuovo contenitore.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Osservatori `Intero → Intero` con fino a due risultati intermedi dipendenti e chiamata con argomento letterale |
| Nuova proprietà del compilatore | Parametri e locali vivono in ambienti distinti ma componibili; il parametro è risolto, tipato e caricato una volta lungo TALE → T0Z1 → RIG1 |
| Avvicinamento a `talec` in TALE | Una routine di fase può ricevere una misura scalare, derivarne altre nominate e restituire un'osservazione verificabile |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Incorporare il letterale nel corpo | Non prova firma, passaggio dell'argomento o ambiente parametrico; respinta |
| Aggiungere subito più parametri | Amplia inutilmente frame e casi di chiamata; rinviata |
| Confondere parametri e locali in un solo indice | Perde la distinzione già codificata in T0Z1/RIG1; respinta |
| Riutilizzare le firme, i riferimenti e le istruzioni esistenti | Minima estensione semantica verificabile; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

Oltre alle forme PNT-0451, ciascun osservatore può avere la forma:

```tale
funzione osserva(seme: Intero) restituisce Intero.
sia primo: Intero = espressione_del_seme.
sia secondo: Intero = espressione_del_primo.
restituisce espressione_del_secondo.
```

L'arità ammessa è zero o uno e l'unico tipo di parametro è `Intero`. Il
nome del parametro deve essere distinto dai locali. Se sono presenti legami,
il primo inizializzatore deve leggere il parametro; senza legami deve leggerlo
il corpo. Restano obbligatorie la dipendenza del secondo legame dal primo e la
lettura dell'ultimo legame nel corpo. La chiamata in `principale` deve avere la
stessa arità e usa un letterale `Intero`.

Sono rifiutati tipo del parametro diverso, arità della firma o della chiamata
maggiore di uno, argomento omesso o aggiunto, nome duplicato e parametro non
usato nel punto che introduce la catena locale.

### 5.2 Costruzione T0Z1

La firma conserva nome, arità, tipo e corpo con la codifica già disponibile.
Il parametro usa il nodo `[11, 1, 1, 0]`; i locali continuano a usare
`[19, 1, 2, indice]`. Il validatore riceve separatamente arità parametrica e
cardinalità locale, così un indice parametro o locale fuori dominio viene
rifiutato prima dell'abbassamento.

Le forme nullarie PNT-0449…0451 restano byte-identiche.

### 5.3 Abbassamento RIG1

La prima lettura del parametro emette l'istruzione `parametro` con indice zero.
Le letture successive e i riferimenti ai locali riusano le destinazioni SSA
già note. Le chiamate da `principale` dichiarano arità uno e inoltrano il
valore del letterale. Quando l'argomento coincide con un letterale atteso già
materializzato, lo stesso valore SSA viene riusato: il contratto di risorse
esistente resta rispettato senza ampliare frame o ABI.

L'istanza positiva produce:

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 679 byte | `683414f6a09a07db350bf505c02eb1b41d0ea2f7e9d903d46aa9ee155be7eafd` |
| RIG1 | 836 byte | `4bdc1edb9609c9d84cca2c445d6e56240c9974b894a771542aaf60dd15a7d064` |
| TALO | 1.340 byte | `c336ac5f70c012280b8fdd993096142d342e211c2b4bcf5e1a75b66500ee2a33` |

Nel primo osservatore il parametro 1 produce `base = 3`, `doppio = 6` e
risultato 7. Nel secondo il parametro 2 attraversa due moltiplicazioni per uno
e produce 2. La prima verifica conserva l'errore 7, la seconda il successo 42
e la composizione termina nativamente con 42.

### 5.4 Compatibilità

Restano byte-identici i prodotti nullari da 567/818, 599/812 e 647/826 byte,
insieme alle istanze storiche. RIM1, TALI, TALO modulare e TALP non cambiano.

## 6. Proprietà

### 6.1 Proprietà garantite

- firma e chiamata concordano su arità zero o uno;
- il solo parametro ammesso ha tipo `Intero` e indice zero;
- parametro e locali non possono condividere il nome;
- il parametro domina il primo legame e ogni uso successivo;
- parametro e inizializzatori sono valutati una volta nel DAG RIG1;
- T0Z1 e RIG1 ostili con indice parametro fuori dominio sono rifiutate;
- la forma principale canonica riusa letterali SSA equivalenti e rispetta il
  contratto di risorse vigente;
- i prodotti precedenti restano byte-identici e il comando pubblico termina 42;
- il coordinatore ospite non analizza né costruisce parametri o legami.

### 6.2 Proprietà non garantite

La proposta non introduce un secondo parametro, tipi parametro diversi da
`Intero`, argomenti non letterali, più di due locali, assegnazione, condizioni,
cicli o strutture dati negli osservatori. Non rende gli osservatori fasi reali
complete del compilatore e non consolida T0Z1/RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-parametriche.tale`](../vettori/nucleo-semantico/osservazioni-fase-parametriche.tale)
   sulla macchina Seed e confrontare T0Z1/RIG1 con dimensioni e impronte del
   §5.3.
2. Convalidare separatamente T0Z1 e RIG1, produrre TALO e Mach-O e attendere
   uscita 42 anche attraverso il comando pubblico.
3. Verificare nel primo grafo un solo caricamento del parametro e il riuso del
   valore di `base`; nel secondo, il riuso SSA del letterale 2 fra argomento e
   valore atteso.
4. Rifiutare sorgenti con tipo errato, argomento omesso o aggiunto, parametro
   inutilizzato e nome locale duplicato.
5. Rifiutare T0Z1 e RIG1 con indice parametro uno.
6. Rieseguire le regressioni PNT-0449…0451, RIM1, T0Z1/RIG1, macchina Seed,
   comando pubblico, documentazione e terminologia.
7. Verificare `FILE_CAP`: la parte anteriore componibile misura 54.691 byte,
   contiene 104 procedure e ha SHA-256
   `5df8517ec959b47dde8b9af86d7545a9afffadbfe6da64ffaab774e1f486be32`;
   il validatore RIG1 misura 63.222 byte, contiene 108 procedure e ha SHA-256
   `995bf9569d6e476764b6046db0c31152b3bb97061d400ee24b66dbf5fbadadf8`;
   la parte posteriore RIG1 misura 59.449 byte, contiene 131 procedure e ha
   SHA-256
   `45062235f4cd00b8e6c33a67f10123b3404321f38572d8ed93559747434e10db`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confusione fra indice parametro e indice locale | Ambienti e tag distinti lungo entrambi i confini |
| Firma e chiamata discordanti | Controllo di arità nel sorgente, nel T0Z1 e nel RIG1 |
| Parametro caricato più volte | Ambiente dell'abbassatore conserva la prima destinazione SSA |
| Superamento delle risorse del backend | Riutilizzo canonico dei letterali SSA equivalenti nel chiamante |
| Regressione delle forme nullarie | Confronti esatti di dimensioni e SHA-256 |
| Superamento di `FILE_CAP` | Golden rigenerati e dimensioni verificate automaticamente |

## 9. Evoluzione e compatibilità

Il passo successivo utile è far corrispondere almeno un osservatore a una
misura prodotta da una fase reale della parte anteriore, mantenendo questo
confine parametrico, oppure introdurre una sequenza locale parametrica solo
insieme a un contratto di risorse esplicito. Ogni ampliamento osservabile
richiede una nuova proposta.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La classe continua a
essere riconosciuta dalla parte anteriore componibile senza discriminanti.

## 11. Sicurezza e determinismo

Sorgente, T0Z1 e RIG1 sono ingressi non fidati. Lunghezze, nomi, arità, tipi,
indici e operandi sono convalidati prima dell'accesso o del collegamento. La
ricorsione riduce strettamente gli intervalli e ogni uso RIG1 riferisce una
definizione precedente. A parità di sorgente, T0Z1, RIG1, TALO e Mach-O
pre-firma sono deterministici.

## 12. Stato attuativo

La candidata è attuata nella parte anteriore Seed componibile, nel validatore,
nell'abbassatore RIG1, negli oracoli ospiti, nei golden e nelle prove
differenziali, di macchina e del comando pubblico. Lo stato **Bozza** rimane
invariato: accettazione e consolidamento richiedono il processo PNT-0000.
