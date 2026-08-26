---
pnt: 0372
titolo: "Migrazione del prodotto centrale nella catena Seed"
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
  - 0365
  - 0366
  - 0369
  - 0371
grado: G2
---

# PNT-0372 — Migrazione del prodotto centrale nella catena Seed

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0372 |
| Titolo | Migrazione del prodotto centrale nella catena Seed |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0323, PNT-0365, PNT-0366, PNT-0369, PNT-0371 |
| Grado | G2 |
| Stato attuativo | Candidato completo da sorgente a Mach-O sulla macchina Seed; non estende il canone Accettato né TALE-Seed |

## 2. Abstract

La proposta porta nel prodotto Seed il sottoinsieme statico del prodotto
centrale definito da PNT-0371. La parte anteriore esistente produce `T0D1`, il
migratore Seed conserva prodotto e accesso totalizzato in `T0Z1`, quindi
l'abbassatore li specializza nelle istruzioni RIG1 di PNT-0369. RIG1 assegna
inoltre il codice di categoria `2` alle procedure senza effetti, già distinte
dalle funzioni nel significato centrale.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Procedure sorgente pure che costruiscono una coppia letterale e ne proiettano staticamente una componente |
| Proprietà del compilatore | Il composto attraversa parte anteriore, forma storica, TALE-0 centrale e RI senza intervento semantico ospitante |
| Avvicinamento a `talec` in TALE | Una struttura necessaria ad alberi e risultati del compilatore entra nella dorsale di bootstrap verificabile |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Incorporare direttamente la RIG1 del vettore | Non prova la parte anteriore né la migrazione semantica; respinta |
| Aggiungere sintassi a TALE-Seed | Confonde linguaggio di bootstrap e linguaggio compilato; respinta |
| Eliminare prodotto e ripiego nella T0Z1 | Perde significato prima della specializzazione; respinta |
| Migrare `T0D1` e specializzare dopo la prova statica | Conserva i confini e riusa capacità esistenti; proposta |

## 5. Specifica / soluzione

### 5.1 Estensione T0Z1

Il sistema dei tipi T0Z1 aggiunge il codice `3` per
`Prodotto[Intero,Intero]`. Le forme ricorsive aggiunte sono:

| Etichetta | Forma | Carico successivo |
| ---: | --- | --- |
| 16 | `prodotto` | tipo `3`, arità `2`, due coppie dimensione `u32` + espressione `Intero` |
| 17 | `accesso_totalizzato` | tipo `1`, tre coppie dimensione `u32` + prodotto, indice e ripiego |

Il migratore accetta il tag postfix `21` soltanto nel profilo storico `T0D1`.
Richiede quattro nodi letterali sulla pila: due componenti, indice e ripiego;
l'indice deve valere zero o uno. La T0Z1 conserva tutti e quattro i valori.

### 5.2 Abbassamento e categoria RIG1

L'abbassatore T0Z1 valida nuovamente struttura, tipi, indice statico e ripiego
letterale. Emette due costanti, `forma_prodotto` e
`componente_prodotto`; indice e ripiego non diventano istruzioni perché la
prova statica e l'assenza di effetti rendono la specializzazione equivalente.

La categoria RIG1 assegna `1` a `funzione` e `2` a `procedura`. Entrambe
richiedono effetti vuoti nel profilo; ogni altro codice è illecito. La categoria
è conservata nel round-trip testuale/binario e non modifica ABI o istruzioni.

## 6. Proprietà

Il sorgente non è incorporato in T0Z1 o RIG1. Prodotto, indice e ripiego sono
tipati prima dell'abbassamento; la RI contiene soltanto una proiezione provata.
Il valore resta locale, immutabile, privo di identità e non attraversa firme o
archi. Nessun costrutto viene aggiunto a TALE-Seed: cambiano soltanto gli
strumenti di bootstrap scritti nel sottoinsieme già esistente.

## 7. Verifica

Il vettore `vettori/dati/secondo.tale` attraversa sulla macchina Seed:

```text
TALE → T0D1 (119 byte) → T0Z1 (76 byte) → RIG1 (80 byte)
     → TALO (292 byte) → Mach-O (20.480 byte) → uscita 42
```

T0Z1, RIG1, TALO e Mach-O coincidono byte per byte con gli oracoli. Il corpus
centrale sale a trenta forme equivalenti. Tre ingressi T0D1 fuori dal profilo
statico sono rifiutati; categoria T0Z1/RIG1 fuori dominio, struttura composta
troncata e indice illecito non raggiungono la parte posteriore. Gli artefatti
seedbc restano sotto il limite di 65.536 byte.

## 8. Rischi e interazioni

PNT-0323 e PNT-0365/0366/0369/0371 restano Bozze. La categoria `procedura` con
effetti vuoti non abilita effetti dichiarati o nascosti. L'accesso dinamico
totalizzato di PNT-0323 resta disponibile nel profilo storico, ma non viene
migrato implicitamente nel profilo centrale statico.

## 9. Evoluzione e compatibilità

Le T0Z1 e RIG1 precedenti restano valide e byte-invariate. I nuovi codici erano
liberi. PNT-0373 aggiunge separatamente il solo prodotto nominato monouso;
PNT-0377 produce direttamente la stessa T0Z1 dal sorgente, lasciando la
migrazione qui definita come radice storica e oracolo byte-identico;
accesso dinamico, più usi, prodotti in firme e trasferimento fra blocchi
richiedono incrementi separati. Una futura parte anteriore TALE potrà produrre
direttamente le stesse forme centrali, eliminando la migrazione storica.

## 10. Profili

Una coppia di letterali `Intero`, indice letterale zero o uno, ripiego
letterale, procedura senza parametri né effetti e risultato `Intero`. Restano
applicabili i limiti di valori virtuali e frame composto di PNT-0369.

## 11. Domande aperte

1. Accesso totalizzato dinamico nella RI generale.
2. Inizializzatori composti calcolati senza duplicazione.
3. Legami e parametri di tipo prodotto.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0323, PNT-0365, PNT-0366, PNT-0369, PNT-0371,
PNT-0377 e questa proposta (Bozze); `docs/agentic/policy-evidenze.md`.
