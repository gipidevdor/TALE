---
pnt: 0466
titolo: "Totalizzazione distinta dell'esito della coordinatrice"
stato: Bozza
tipo: Standard
creata: 2026-09-15
aggiornata: 2026-09-15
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
  - 0323
  - 0324
  - 0351
  - 0363
  - 0365
  - 0366
  - 0369
  - 0371
  - 0372
  - 0411
  - 0414
  - 0416
  - 0422
  - 0443
  - 0445
  - 0446
  - 0447
  - 0449
  - 0450
  - 0451
  - 0452
  - 0453
  - 0454
  - 0455
  - 0456
  - 0457
  - 0458
  - 0459
  - 0460
  - 0461
  - 0462
  - 0463
  - 0464
  - 0465
grado: G2
---

# PNT-0466 — Totalizzazione distinta dell'esito della coordinatrice

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0466 |
| Titolo | Totalizzazione distinta dell'esito della coordinatrice |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-15 / 2026-09-15 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0323, PNT-0324, PNT-0351, PNT-0363, PNT-0365, PNT-0366, PNT-0369, PNT-0371, PNT-0372, PNT-0411, PNT-0414, PNT-0416, PNT-0422, PNT-0443, PNT-0445…0465 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta aggiunge, dopo la coordinatrice PNT-0465, un confine di procedura
distinto per la politica di totalizzazione. `principale` passa l'esito della
coordinatrice al consumatore storico `combina`, insieme a `errore(0)` e al
ripiego finale zero. Il tag attraversa quindi una seconda chiamata prima di
essere ridotto a `Intero`. Non vengono aggiunti tipi, operazioni, tag, ABI,
formati o profili pubblici. La proposta è **Bozza** e non modifica il canone
Accettato.

## 3. Motivazione

PNT-0465 separa la produzione dell'esito dalla sua riduzione, ma lascia la
politica direttamente incorporata nell'involucro. Una catena di compilazione
più autosufficiente deve poter passare lo stato diagnostico a uno stadio
successivo nominato, conservando in modo osservabile tag e carico lungo un
ulteriore arco di chiamata.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Programmi nei quali un risultato della coordinatrice attraversa una seconda procedura prima della totalizzazione |
| Nuova proprietà del compilatore | Chiamata composta con tre argomenti, incluso un esito neutro esplicito, senza perdere il tag del primo argomento |
| Avvicinamento a `talec` in TALE | Lo stato diagnostico di una fase può essere consegnato a un confine di politica distinto dal coordinamento |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare `recupera` direttamente in `principale` | Non esercita un secondo confine di procedura; respinta |
| Aggiungere una nona procedura | Amplia la raccolta nominale senza necessità; respinta |
| Sostituire la quinta procedura storica | Renderebbe instabili i profili precedenti; respinta |
| Riutilizzare `combina` con un esito neutro | Mantiene otto record e rende distinto il confine; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La coordinatrice conserva la forma e la firma PNT-0465. L'involucro nullario
deve terminare con la forma delimitata:

```text
restituisce combina(
  C(F(elemento(sequenza(1, 2), 0, 0))),
  errore(0),
  0
).
```

`C` è la coordinatrice, `F` la fase distinta e `combina` la quinta procedura
già risolta nella tabella nominale. Il primo argomento è l'esito della
coordinatrice; il secondo è esattamente `errore(0)`; il terzo è il letterale
zero. Nome diverso, variante `successo`, carico non zero o ripiego finale non
zero sono rifiutati dalla classe delimitata.

L'esito neutro non nasconde una diagnostica: la semantica storica di `combina`
totalizza prima l'esito della coordinatrice e consulta il secondo solo se il
primo è errore. Nel vettore positivo il primo è `successo(42)`.

### 5.2 T0Z1, RIG1 e risorse

T0Z1 conserva nell'espressione di `principale` una chiamata alla quinta
procedura con tre argomenti: chiamata composta alla coordinatrice, costruzione
di `errore(0)` e letterale zero. Il documento resta composto da otto procedure;
le prime sette e la coordinatrice sono byte-identiche a PNT-0465.

RIG1 calcola una volta ingresso, fase e coordinatrice; costruisce quindi il
risultato neutro e chiama la procedura all'indice `4`. `principale` usa dieci
valori virtuali, entro il limite di sedici. Il limite di 32 celle interne
introdotto da PNT-0465 resta invariato.

### 5.3 Vettore ed evidenze

Il vettore
[`osservazioni-fase-totalizzatore-distinto.tale`](../vettori/nucleo-semantico/osservazioni-fase-totalizzatore-distinto.tale)
produce `successo(42)` nella coordinatrice e lo totalizza attraverso `combina`.
L'uscita nativa è 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 976 byte | `63253050f78e06a303b231fb54935c196fcb331b8d96713f4be14935cdaf6710` |
| RIG1 | 1.110 byte | `c3f6f16b74b25f8f7cf074ab0864082f8bf0d55ccc8412c5390da9ffdf02258e` |
| TALO | 1.756 byte | `b50fa2c8e402d224a36ca0e2bc4fe29b45aab7d759e1753fcf6c6aca1f267e48` |

I prodotti SeedBC correnti misurano 63.982 byte per la parte anteriore
componibile (197 procedure, SHA-256
`e00534aa09349ff859f54be53f21c673a4042223faab6dcd3924fe66890a7ed8`),
65.387 byte per il validatore RIG1 (126 procedure, SHA-256
`183c0127a90935175585d0e27420bf1849ea6411efb30fe797496a9611fedcec`) e
61.873 byte per la parte posteriore RIG1 (148 procedure, SHA-256
`d68dfe347d74c385e86d6bb3e2113535fd627480cac94492b2985b7397818bdd`).
Le forme PNT-0449…0465 restano byte-identiche.

L'involucro d'ingresso raggruppa fino a otto parole da otto byte. Con 2.048
byte di sorgente misura 65.414 byte e lascia 122 byte sotto `FILE_CAP`, senza
cambiare l'elenco osservato dalla procedura Seed.

## 6. Proprietà

### 6.1 Proprietà garantite

- coordinatrice e totalizzatore restano procedure distinte;
- il risultato della coordinatrice è valutato una volta e passato per valore;
- variante e carico attraversano la seconda chiamata senza conversioni;
- il secondo esito e il ripiego sono entrambi zero ma restano distinti e tipati;
- T0Z1 e RIG1 sono ricodificabili byte per byte;
- TALO, Mach-O pre-firma e uscita 42 sono deterministici;
- gli artefatti T0Z1/RIG1/TALO PNT-0449…0465 restano byte-identici;
- i prodotti SeedBC e l'involucro massimo restano entro 65.536 byte.

### 6.2 Proprietà non garantite

La proposta non introduce una procedura di totalizzazione generale, risultati
parametrici, diagnostiche testuali, accumulo di errori, effetti, memoria,
compilazione separata della fase o un profilo pubblico. Non consolida T0Z1 o
RIG1 nel canone.

## 7. Verifica

1. Confrontare il T0Z1 Seed con l'oracolo indipendente e ricodificarlo.
2. Verificare indice del totalizzatore, variante e carico dell'esito neutro.
3. Abbassare in RIG1, verificare singola valutazione e ordine dei tre argomenti.
4. Ricodificare ed eseguire RIG1 ottenendo 42.
5. Rifiutare nome, variante, carico, ripiego e indici corrotti.
6. Produrre TALO, collegare il Mach-O ed eseguire il comando pubblico.
7. Ripetere la catena positiva e due casi negativi nella macchina di Fondazione.
8. Rieseguire regressioni SeedBC, terminologia e documentazione.

La verifica attuativa copre quattro sorgenti ostili, due mutazioni T0Z1 e tre
mutazioni RIG1. Due sorgenti ostili attraversano inoltre la macchina di
Fondazione e producono TFD1.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Perdere il tag fra le due chiamate | Costruzione e argomento RIG1 verificati anche con mutazioni negative |
| Confondere esito neutro e ripiego scalare | Tipi, ordine e valori sono ricostruiti canonicamente |
| Alterare la quinta procedura storica | Il suo record resta byte-identico; cambia soltanto `principale` |
| Esaurire `FILE_CAP` | Involucro a 512 bit e misura sul caso limite da 2.048 byte |

## 9. Evoluzione e compatibilità

Il prossimo incremento utile rende la politica di totalizzazione nominalmente
parametrica oppure porta lo stesso attraversamento in un'altra grammatica
composta, senza ampliare i formati. Ogni variazione osservabile richiede una
proposta dedicata.

## 10. Profili

La proposta non introduce un profilo pubblico e non modifica alcun profilo
Accettato. Estende soltanto la classe candidata PNT-0411 riconosciuta dal
comando unificato.

## 11. Riferimenti

- [PNT-0465](PNT-0465-esito-diagnostico-coordinatrice.md)
- [`progetto-tale.md`](../../agentic/progetto-tale.md)
- [`SCALA-AUTOSUFFICIENZA.md`](../../progetto/SCALA-AUTOSUFFICIENZA.md)
- [`STRATEGIA-DI-AUTOCOMPILAZIONE.md`](../../progetto/STRATEGIA-DI-AUTOCOMPILAZIONE.md)
