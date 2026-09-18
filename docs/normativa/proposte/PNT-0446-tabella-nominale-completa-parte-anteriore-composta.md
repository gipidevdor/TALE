---
pnt: 0446
titolo: "Tabella nominale completa nella parte anteriore composta"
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
  - 0411
  - 0414
  - 0416
  - 0443
  - 0444
  - 0445
grado: G2
---

# PNT-0446 — Tabella nominale completa nella parte anteriore composta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0446 |
| Titolo | Tabella nominale completa nella parte anteriore composta |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-10 / 2026-09-10 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443…0445 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta completa, per la classe composta PNT-0411, la lettura delle
dichiarazioni e la risoluzione delle chiamate introdotte gradualmente da
PNT-0445. I nomi dei due osservatori, dei due verificatori e del consumatore
provengono dal sorgente; solo `principale` conserva il ruolo pubblico fisso.
T0Z1 e RIG1 derivano dimensioni e contenuto dei cinque simboli senza cambiare
codifica, ABI, profili o semantica. La proposta è **Bozza** e non modifica il
canone Accettato.

## 3. Motivazione

PNT-0445 rimuove i due nomi incorporati degli osservatori, ma il medesimo
riconoscitore continua a dipendere da `verificaSintassi`, `verificaTipi` e
`gestisce`. Questa asimmetria impedisce alla parte anteriore Seed di dimostrare
una tabella nominale completa anche nella più ampia classe composta disponibile.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Ridenominazioni alfabetiche indipendenti di tutte le cinque funzioni non d'ingresso PNT-0411 |
| Nuova proprietà del compilatore | Sei dichiarazioni ordinate, cinque nomi sorgente e ogni chiamata associati prima dell'emissione T0Z1 |
| Avvicinamento a `talec` in TALE | Nessun identificatore di procedura applicativa resta incorporato nella classe, salvo l'ingresso `principale` |

La risoluzione appartiene alla parte anteriore perché determina gli indici di
procedura serializzati. Il coordinatore ospite continua a trasportare artefatti
e diagnostiche senza interpretare il programma.

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare i tre nomi storici | Lascia incompleta l'analisi nominale; respinta |
| Introdurre una tabella generale per ogni grammatica TALE | Estensione troppo ampia per un singolo incremento verificabile; rinviata |
| Scrivere i nomi soltanto in T0Z1 senza risolvere le chiamate | Produrrebbe artefatti nominalmente incoerenti; respinta |
| Parametrizzare le cinque dichiarazioni nella classe chiusa PNT-0411 | Minimo incremento completo e riproducibile; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

Ordine, firme, parametri, corpi, legami locali e flusso restano quelli di
PNT-0411/PNT-0445. I cinque identificatori non d'ingresso sono sequenze non
vuote di lettere ASCII, devono essere distinti fra loro e non possono essere
`principale`. I parametri `atteso`, `osservato`, `primo`, `secondo` e `ripiego`
restano parte della forma chiusa e non diventano nominalmente parametrici.

Le due chiamate esterne nei legami di `principale` devono risolvere i due
verificatori dichiarati; le due chiamate annidate devono risolvere i rispettivi
osservatori; la restituzione deve risolvere il consumatore. Un riferimento
diverso produce `TALE-E-TALEC-NOME-001`; una dichiarazione duplicata produce
`TALE-E-TALEC-NOME-002`. In entrambi i casi il comando pubblico non conserva
un prodotto parziale.

### 5.2 Costruzione T0Z1

Siano `n0…n4` le lunghezze, nell'ordine, dei due osservatori, dei due
verificatori e del consumatore. I sei record misurano:

```text
35+n0, 35+n1, 91+n2, 91+n3, 75+n4, 139 byte
```

Il documento misura:

```text
476 + n0 + n1 + n2 + n3 + n4 byte
```

Le chiamate conservano gli indici risolti `0…4`; `principale` resta all'indice
`5`. Il validatore attraversa i record mediante le dimensioni incorporate,
estrae i cinque simboli e ricostruisce l'istanza attesa prima di accettarla.

### 5.3 Abbassamento RIG1

Lo stadio comune consuma soltanto T0Z1 convalidata. Le procedure RIG1 misurano:

```text
53+n0, 53+n1, 154+n2, 154+n3, 197+n4, 110 byte
```

con intestazione da 10 byte; il documento misura pertanto:

```text
731 + n0 + n1 + n2 + n3 + n4 byte
```

Anche il validatore RIG1 ricostruisce byte per byte il documento atteso. TALO,
Mach-O, convenzione di chiamata e comportamento nativo non cambiano.

### 5.4 Compatibilità

I costruttori PNT-0445 restano involucri dei nuovi costruttori completi con i
tre nomi storici. Il vettore PNT-0445 conserva T0Z1 da 534 byte con SHA-256
`5452337f36c245076e92a3d9155e87dd260d67375a3a31cf700fae3838fd8890`
e RIG1 da 789 byte con SHA-256
`9c33a0f8f803726ee5f972e4a4fa0b7ebd4a4f1b31c6c98c616d91ede97100e1`.
Il vettore storico PNT-0411 conserva rispettivamente 538 e 793 byte e le
uscite native 42/30/24/37.

## 6. Proprietà

### 6.1 Proprietà garantite

- i cinque nomi sorgente sono conservati senza normalizzazione in T0Z1 e RIG1;
- dichiarazioni e chiamate vengono associate prima dell'emissione;
- le dimensioni dipendono soltanto dalle cinque lunghezze nominali;
- duplicati e riferimenti ignoti producono TFD1 deterministica e atomica;
- costruttori e validatori storici mantengono le impronte precedenti;
- il coordinatore ospite non analizza nomi, tipi o espressioni.

### 6.2 Proprietà non garantite

La proposta non consente riordinamento delle dichiarazioni, parametri
rinominati, corpi generali o una tabella nominale condivisa da tutte le
grammatiche. T0Z1 e RIG1 restano formati candidati e non sostituiscono RIM1
Accettata.

## 7. Verifica

1. Compilare il vettore con `sondaSintassi`, `sondaTipi`,
   `controllaSintassi`, `controllaTipi` e `combina` sulla macchina Seed.
2. Confrontare T0Z1 da 535 byte, SHA-256
   `ef560b730cca67bae4c158107fe1fc3e04c22a3f82bf0ad58fd729a4b9daaf45`.
3. Abbassare dal file T0Z1 e confrontare RIG1 da 790 byte, SHA-256
   `17b44f93a7fb2fdf61e4e2796c1cfed09102e5e27a266df21f752a41ac95296f`.
4. Convalidare RIG1, compilare con il comando pubblico e osservare lo stato
   nativo 42.
5. Provare verificatore ignoto, verificatore duplicato, consumatore ignoto e
   consumatore duplicato; attendere `NOME-001`/`NOME-002` senza uscita parziale.
6. Rieseguire PNT-0411 e PNT-0445 controllando dimensioni, impronte e uscite.
7. Rieseguire prove Seed, RIG1 ostili, semantica, documentazione e terminologia.

Il vettore positivo è
[`osservazioni-fase-tutti-nomi-parametrici.tale`](../vettori/nucleo-semantico/osservazioni-fase-tutti-nomi-parametrici.tale).

## 8. Rischi e interazioni

L'estensione delle lunghezze nominali aumenta il numero di offset derivati da
ingressi non fidati. Il rischio è confinato dai limiti del documento, dalla
dimensione incorporata in ogni record e dalla ricostruzione byte per byte. La
proposta interagisce con PNT-0443 per il confine T0Z1 comune e con PNT-0445 per
la compatibilità dei costruttori; non modifica le PNT Accettate di RIM1, TALI,
TALO o TALP.

## 9. Evoluzione e compatibilità

La modifica è additiva nel dominio candidato. I sorgenti storici producono gli
stessi byte tramite involucri compatibili; non serve migrazione. Consumatori di
T0Z1/RIG1 che convalidano record auto-descrittivi non richiedono modifiche.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La nuova istanza resta
nel percorso componibile candidato PNT-0411 e non aggiunge discriminanti RIM1,
opzioni del comando o conteggi modulari.

## 11. Sicurezza e determinismo

Nomi e dimensioni sono convalidati prima di interpretare i record. Ogni stadio
ricostruisce l'istanza attesa e la confronta byte per byte; nessun hash o nome
fornito dall'ingresso sceglie codice ospite. A parità di sorgente, T0Z1, RIG1,
TALO pre-firma e Mach-O pre-firma restano deterministici.

## 12. Stato attuativo

La candidata è attuata nella parte anteriore Seed componibile, nei costruttori
e validatori T0Z1/RIG1, nell'oracolo ospite e nelle prove di prodotto. Lo stato
**Bozza** rimane invariato: accettazione e consolidamento richiedono il processo
PNT-0000.
