---
pnt: 0456
titolo: "Misura dipendente dal parametro della coordinatrice"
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
  - 0453
  - 0454
  - 0455
grado: G2
---

# PNT-0456 — Misura dipendente dal parametro della coordinatrice

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0456 |
| Titolo | Misura dipendente dal parametro della coordinatrice |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-11 / 2026-09-11 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0005…0007, PNT-0013, PNT-0316, PNT-0319, PNT-0363, PNT-0365, PNT-0366, PNT-0411, PNT-0414, PNT-0416, PNT-0443, PNT-0445…0455 |
| Grado | G2 |
| Stato attuativo | Candidata attuata e verificata |

## 2. Abstract

La proposta estrae la coordinazione PNT-0455 da `principale` in una funzione
unaria `coordina(base: Intero)`. La misura è la somma di due riferimenti al
parametro; `principale` resta il punto d'ingresso nullario e chiama
esplicitamente la coordinatrice con un letterale. T0Z1 conserva sette procedure,
il parametro, tre locali e l'involucro. RIG1 carica il parametro una volta,
riusa la stessa definizione nei due operandi e mantiene una chiamata esplicita
dall'ingresso. La proposta è **Bozza**: non modifica formati, ABI, effetti,
profili pubblici o limiti di risorse e non cambia il canone Accettato.

## 3. Motivazione

PNT-0455 dimostra la dipendenza fra locali dello stesso chiamante, ma la base
resta incorporata nella routine d'ingresso. Una coordinatrice parametrica è il
passo minimo che rende il calcolo riusabile e avvicina la forma alle routine di
fase di un compilatore, senza rendere parametrico `principale` né introdurre un
nuovo meccanismo d'ingresso.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Una funzione coordinatrice `Intero → Intero` con misura e risultati locali, invocata da un ingresso nullario |
| Nuova proprietà del compilatore | Parametro, ambiente locale e chiamata interprocedurale attraversano lo stesso T0Z1/RIG1 con indici e firme verificabili |
| Avvicinamento a `talec` in TALE | Una fase riusabile può ricevere una misura di ingresso, derivarla e inoltrarla a osservatori distinti |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Rendere `principale` unaria | Violerebbe il contratto d'ingresso eseguibile; respinta |
| Conservare la base come locale in `principale` | È il comportamento PNT-0455 e non aggiunge riuso interprocedurale; respinta |
| Introdurre un nuovo formato o una nuova istruzione RIG1 | Le firme e la chiamata esistenti rappresentano già il caso; respinta |
| Aggiungere una coordinatrice unaria e un involucro nullario | Mantiene espliciti ingresso, parametro e arco di chiamata; adottata |

## 5. Specifica / soluzione

### 5.1 Forma sorgente candidata

La coda delle cinque funzioni PNT-0411 è esattamente:

```text
funzione coordina(base: Intero) restituisce Intero.
sia misura: Intero = base più base.
sia primo: RisultatoIntero = verificaA(base, osservaA(misura)).
sia secondo: RisultatoIntero = verificaB(misura, osservaB(misura)).
restituisce combina(primo, secondo, ripiego).
funzione principale() restituisce Intero.
restituisce coordina(a).
```

I nomi strutturali `coordina`, `base`, `misura`, `primo`, `secondo` e
`principale` sono fissi; i cinque nomi iniziali restano parametrici e risolti
dalla tabella nominale condivisa. `a` appartiene a `0…32767`; `ripiego`
appartiene a `0…65535`. I due osservatori sono unari. Operatori, riferimenti,
valori attesi, ordine, firma o involucro diversi sono fuori profilo.

### 5.2 T0Z1

Il documento contiene sette procedure. `coordina` ha un parametro `Intero` di
indice 0 e tre locali densi:

| Indice | Tipo | Inizializzatore |
| ---: | --- | --- |
| 0 | `Intero` | somma dei riferimenti al parametro 0 |
| 1 | `Risultato[Intero,Intero]` | prima verifica: atteso parametro 0, osservatore con locale 0 |
| 2 | `Risultato[Intero,Intero]` | seconda verifica: atteso locale 0, osservatore con locale 0 |

La chiamata finale usa i locali 1 e 2. La settima procedura `principale` è
nullaria e contiene una chiamata a `coordina` con il letterale `a`. Il
validatore ricostruisce l'intero documento e lo confronta byte per byte.

### 5.3 RIG1 e risorse

`coordina` contiene otto definizioni SSA e nove istruzioni: parametro `d0`,
somma `d1`, due osservazioni, due verifiche, ripiego, consumo e rientro. `d0`
è usato due volte dalla somma; `d1` è usato dai due osservatori e come
secondo atteso. `principale` contiene una costante, la chiamata a `coordina` e
il rientro. Le quindici componenti della coordinatrice restano sotto il limite
vigente di sedici; non servono spill o nuove istruzioni.

### 5.4 Vettore, prodotti e impronte

Il vettore usa `a = 1`, `misura = 2` e `ripiego = 24`. La prima verifica
produce errore, la seconda successo 42 e `combina` termina con 42.

| Confine | Dimensione | SHA-256 |
| --- | ---: | --- |
| T0Z1 | 757 byte | `58ecd20802299c55d563e1d016782ab717e78d6b46b72974765135960681894a` |
| RIG1 | 888 byte | `8f2c60538a2d0b6cf6cf799dc9c2b5425f5946a02b2ffd389aa33cddf30e0780` |
| TALO | 1.437 byte | `775c58ce85f53f4e661a7baed02223f34664be33cdb7dabe4a77bfd8095686b6` |

I prodotti SeedBC rigenerati misurano 62.439 byte per la parte anteriore
componibile (108 procedure, SHA-256
`324feb75eb5e5ecbdbafd63b0f174bdd38873b0172db04b4c54da08194699010`),
65.195 byte per il validatore RIG1 (111 procedure, SHA-256
`650aaf328f6b094518d904526de988cbc0ad494c8c4dc109eb10fd1ac445aeb6`)
e 61.422 byte per il backend RIG1 (134 procedure, SHA-256
`2f34dc6373c4387f32f72cb736a038a84808ac02da80aecfff0ab7b29f2cea84`).
Il trasformatore RIG1 esterno composto con il vettore misura 44.555 byte, con
SHA-256
`df3d366ca9426fda5adace0383b71b142248786114efad7435802b2b1db3f9c7`.
L'involucro della parte anteriore materializza l'ingresso esterno in parole da
otto byte: il caso limite da 2.048 byte misura 64.651 byte e conserva quindi
885 byte di margine sotto `FILE_CAP`, senza alterare la lista vista da Seed.

### 5.5 Compatibilità

Il vettore PNT-0455 resta byte-identico: T0Z1 727 byte, RIG1 832 byte e TALO
1.340 byte con le impronte pubblicate nella proposta precedente. RIM1, TALI,
TALO modulare, TALP, ABI e profili pubblici restano invariati.

## 6. Proprietà

### 6.1 Proprietà garantite

- `principale` resta nullaria e l'arco verso `coordina` è esplicito;
- il parametro domina misura, valori attesi e chiamate della coordinatrice;
- T0Z1 conserva firma, riferimenti e tre indici locali densi;
- RIG1 definisce una volta parametro e misura e ne verifica ogni riuso;
- i validatori specializzati rifiutano conteggio, firma, indice, destinazione o
  riferimento incoerenti;
- il limite di risorse e i prodotti PNT-0455 e precedenti restano invariati;
- il comando pubblico conserva la RIG1 verificata e produce un Mach-O con
  uscita 42.

### 6.2 Proprietà non garantite

La proposta non ammette nomi strutturali arbitrari, più parametri, assegnazione,
più di una misura, sequenze locali arbitrarie, condizioni, cicli, strutture dati
o più di due consumatori. Non consolida T0Z1 o RIG1 nel canone.

## 7. Verifica

1. Compilare
   [`osservazioni-fase-misura-parametro-chiamante.tale`](../vettori/nucleo-semantico/osservazioni-fase-misura-parametro-chiamante.tale)
   sulla macchina Seed e confrontare T0Z1, RIG1 e TALO con il §5.4.
2. Confrontare T0Z1 con l'oracolo semantico ospite e ricodificarlo byte per
   byte con il decodificatore indipendente.
3. Ispezionare parametro, tre locali, settima procedura e chiamata d'ingresso.
4. Corrompere separatamente riferimenti T0Z1, caricamento parametro, operandi
   SSA e indice della chiamata RIG1; verificarne il rifiuto.
5. Rifiutare nome, tipo, operatore, argomento, atteso, arità e overflow
   incoerenti con diagnostica TFD1.
6. Eseguire il comando pubblico fino al Mach-O, confrontare la RIG1 conservata
   e attendere uscita 42.
7. Rieseguire regressioni PNT-0449…0455, verifiche SeedBC, documentazione,
   terminologia e riproducibilità dei prodotti.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| `principale` non più eseguibile | Involucro nullario obbligatorio e verificato |
| Confusione fra parametro e locale | Categorie e indici distinti in T0Z1; caricamento esplicito in RIG1 |
| Duplicazione della base o della misura | Ricostruzione canonica e mutazioni dei singoli usi |
| Overflow della somma | Argomento d'ingresso limitato a 32767 prima dell'abbassamento |
| Saturazione della parte anteriore con l'ingresso massimo | Involucro impacchettato a parole; prova a 2.048 byte da 64.651 byte |
| Saturazione del prodotto validatore | Verifica `FILE_CAP`; 65.195 byte su 65.536 |

## 9. Evoluzione e compatibilità

Il passo successivo utile potrà rendere parametrici i nomi strutturali della
coordinatrice oppure aggiungere una seconda misura dipendente entro un contratto
di risorse esplicito. Entrambe le estensioni sono osservabili e richiedono una
nuova proposta.

## 10. Profili

Non viene introdotto né ampliato alcun profilo pubblico. La forma è
riconosciuta dalla parte anteriore componibile e attraversa gli stessi confini
T0Z1 e RIG1 delle proposte precedenti.
