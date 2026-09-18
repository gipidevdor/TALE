---
pnt: 0453
titolo: "Misure aritmetiche chiuse nelle chiamate agli osservatori"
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
  - 0452
grado: G2
---

# PNT-0453 — Misure aritmetiche chiuse nelle chiamate agli osservatori

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0453 |
| Titolo | Misure aritmetiche chiuse nelle chiamate agli osservatori |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0452 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta estende la chiamata unaria PNT-0452: l'argomento di un osservatore
può essere una misura aritmetica chiusa di letterali `Intero`, anziché un solo
letterale. La parte anteriore valuta l'espressione una volta e la normalizza nel
letterale T0Z1 equivalente; l'abbassamento RIG1, l'ABI e i formati restano
invariati. Underflow, overflow, nomi e chiamate nell'argomento sono rifiutati
prima della costruzione di T0Z1. La proposta è **Bozza** e non modifica il
canone Accettato.

## 3. Motivazione

PNT-0452 collega firma, parametro e chiamata, ma il chiamante può soltanto
incorporare una costante. Un compilatore deve anche derivare una piccola misura
da dati statici — per esempio il numero di elementi esclusi da un insieme — e
passarla a una fase senza richiedere un nuovo locale o una nuova ABI. La
normalizzazione anticipata rende questa capacità osservabile nel sorgente e
mantiene minimo il confine semantico.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Chiamate agli osservatori `Intero → Intero` con argomento aritmetico chiuso |
| Nuova proprietà del compilatore | La parte anteriore valuta e canonizza deterministicamente una misura statica prima di T0Z1 |
| Avvicinamento a `talec` in TALE | Una routine di fase può ricevere una misura derivata dal chiamante, non soltanto una costante incorporata |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare l'albero dell'argomento in T0Z1 e RIG1 | Aggiunge valori SSA al chiamante senza necessità per una misura interamente statica; rinviata |
| Introdurre un locale in `principale` | Amplia la forma chiusa del consumatore e duplica una capacità già esprimibile; respinta |
| Valutare l'espressione nel coordinatore ospite | Violerebbe il confine della catena Seed; respinta |
| Piegare l'espressione nella parte anteriore Seed | Conserva il T0Z1 canonico e riusa l'abbassamento esistente; adottata |

## 5. Specifica / soluzione

### 5.1 Dominio sorgente candidato

Per ciascuna chiamata unaria agli osservatori PNT-0452, l'argomento può essere:

```text
misura := letterale
        | misura più letterale
        | letterale meno letterale
        | misura per letterale
```

La forma concreta segue l'associatività già applicata dal parser aritmetico.
Tutti i nodi devono essere chiusi: non sono ammessi nomi, riferimenti locali,
parametri, chiamate, effetti, condizioni o strutture dati. Ogni valore
intermedio e il risultato devono appartenere a `0…65535`. Una sottrazione
negativa e un'addizione o moltiplicazione oltre il dominio sono rifiutate.

### 5.2 Normalizzazione T0Z1

`PiegaEspressioneAritmeticaChiusaF0` visita la forma postfix prodotta dal parser
Seed, mantiene una pila di valori `u16` e applica ciascun operatore una sola
volta. La chiamata T0Z1 contiene il nodo letterale del risultato. Ne segue la
proprietà di canonicità:

```text
T0Z1(chiamata(osserva, misura)) = T0Z1(chiamata(osserva, valore(misura)))
```

La sorgente non è incorporata in T0Z1. L'uguaglianza è quindi byte per byte e
non soltanto semantica.

### 5.3 Abbassamento e prodotti

RIG1 riceve il letterale normalizzato e usa senza modifiche la forma canonica
PNT-0452. Il vettore positivo passa `4 meno 2` a `sondaSintassi`; la misura
diventa 2, l'osservatore produce 9, la prima verifica produce `errore(9)`, la
seconda `successo(42)` e `combina` termina con 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 679 byte | `751819cc1681db68a9c9d0d6767ea45cb543b266d28db5b7c363622ac3f55de2` |
| RIG1 | 836 byte | `110cd99ce023715c4c4ffc6aca4269d4744ee87ab54564c192f01c9c2eb94773` |
| TALO | 1.340 byte | `92fbfb8a7be4caa7aee25451ddcd8fca0edc87cf66ce1b674b6e094bb42e578f` |

### 5.4 Compatibilità

Il vettore PNT-0452 resta byte-identico: T0Z1 679 byte con SHA-256
`683414f6a09a07db350bf505c02eb1b41d0ea2f7e9d903d46aa9ee155be7eafd`
e RIG1 836 byte con SHA-256
`4bdc1edb9609c9d84cca2c445d6e56240c9974b894a771542aaf60dd15a7d064`.
Restano invariati RIM1, TALI, TALO modulare, TALP, ABI e profili pubblici.

## 6. Proprietà

### 6.1 Proprietà garantite

- l'argomento calcolato è privo di nomi, chiamate ed effetti;
- la valutazione è deterministica e avviene interamente nella parte anteriore
  Seed;
- ogni risultato intermedio resta nel dominio `0…65535`;
- la forma T0Z1 coincide byte per byte con quella dell'argomento letterale
  equivalente;
- il validatore T0Z1 e il validatore RIG1 continuano a operare prima
  dell'interpretazione o del collegamento;
- i prodotti PNT-0452 e precedenti restano byte-identici;
- il comando pubblico produce RIG1, TALO e Mach-O e termina con uscita 42;
- il coordinatore ospite non analizza, valuta o normalizza l'espressione.

### 6.2 Proprietà non garantite

La proposta non conserva l'albero della misura oltre il frontend, non ammette
misure dipendenti da nomi o valori dinamici, non introduce più parametri, più
locali, assegnazione, condizioni, cicli o strutture dati nel chiamante. Non
consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-misure-calcolate.tale`](../vettori/nucleo-semantico/osservazioni-fase-misure-calcolate.tale)
   sulla macchina Seed e confrontare T0Z1, RIG1 e TALO con dimensioni e
   impronte del §5.3.
2. Sostituire `4 meno 2` con `2`, `1 più 1` e `1 per 2` e verificare
   l'uguaglianza byte per byte del T0Z1, coprendo separatamente i tre
   operatori.
3. Convalidare separatamente T0Z1 e RIG1, ricodificare RIG1 con l'oracolo e
   verificare l'uscita semantica 42.
4. Eseguire il comando pubblico fino al Mach-O e attendere uscita 42.
5. Rifiutare almeno `65535 più 1`, `1 meno 2` e una misura con nome libero,
   senza produrre un'uscita parziale.
6. Rieseguire le regressioni PNT-0449…0452, la macchina Seed, l'oracolo T0Z1,
   la documentazione e la terminologia.
7. Verificare `FILE_CAP`: la parte anteriore componibile misura 55.517 byte,
   contiene 105 procedure e ha SHA-256
   `a97aeffd6bba731db5b2e697854a39f98141ac1213e8a26bc3a535df44416fd3`; i prodotti RIG1 restano quelli registrati da
   PNT-0452.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Divergenza tra espressione e letterale canonico | Confronto T0Z1 byte per byte con la sorgente normalizzata |
| Underflow o overflow silenzioso | Controllo di dominio dopo ogni operatore |
| Valutazione di un nome o di una chiamata | Forma postfix chiusa e insieme di tag ammessi esplicito |
| Regressione della chiamata PNT-0452 | Dimensioni e SHA-256 storici verificati |
| Superamento di `FILE_CAP` | Golden rigenerato e dimensione controllata automaticamente |

## 9. Evoluzione e compatibilità

Il passo successivo utile potrà conservare nel confine semantico una misura
dipendente da un valore del chiamante, quando esisterà una classe concreta che
ne giustifichi il costo SSA e il contratto di risorse. Tale ampliamento resta
osservabile e richiede una nuova proposta.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La classe continua a
essere riconosciuta dalla parte anteriore componibile senza discriminanti.
