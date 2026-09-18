---
pnt: 0437
titolo: "Pacchetto TALO nell'invocazione comune"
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
  - 0004
  - 0005
  - 0013
  - 0316
  - 0329
  - 0340
  - 0341
  - 0414
  - 0428
  - 0436
grado: G2
---

# PNT-0437 — Pacchetto TALO nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0437 |
| Titolo | Pacchetto TALO nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329, PNT-0340, PNT-0341, PNT-0414, PNT-0428, PNT-0436 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come regressione candidata; PNT-0438 usa TALP v2 nell'invocazione comune |

## 2. Abstract

La proposta integra il pacchetto auto-delimitante TALP v1 di PNT-0341 nella
catena a quattro sorgenti dell'invocazione comune. I quattro TALO continuano a
essere prodotti e conservati separatamente; uno stadio Seed li serializza in un
TALP v1 e il collegatore Seed riceve una sola coppia `(pacchetto, dimensione)`.

Il coordinatore ospite trasferisce byte fra gli stadi, ma non costruisce, non
interpreta e non riordina il pacchetto. Non vengono introdotti un profilo, un
formato o un comando nuovi.

## 3. Motivazione

PNT-0436 ha eliminato il ruolo posizionale dei TALO, ma il coordinatore deve
ancora materializzare quattro ingressi distinti per ogni invocazione del
collegatore. PNT-0341 ha già definito e attuato il confine serializzato adatto;
manca la sua integrazione nella catena che parte da file sorgente esterni.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Lo stesso grafo modulare a diamante quando la collezione di TALO attraversa il confine fra strumenti come un solo artefatto binario |
| Nuova proprietà del compilatore | Uno stadio Seed produce TALP v1 e il collegatore pubblico ne valida delimitazione, consumo completo e identità degli oggetti |
| Avvicinamento a `talec` in TALE | Il coordinatore non deve più conoscere cardinalità, offset o ruoli dei quattro ingressi del linker; la collezione scambiabile è prodotta e consumata da codice Seed |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare quattro coppie esterne | Non realizza il confine serializzato già Accettato; respinta |
| Concatenare i TALO in Python | Sposta formato e delimitazione nell'ospite; respinta |
| Eliminare i quattro TALO dopo il pacchettamento | Confonderebbe contenitore e compilazione separata; respinta |
| Integrare TALP v2 o il grafo generale | Anticipa capacità successive senza necessità; respinta |
| Produrre e consumare TALP v1 in due stadi Seed distinti | Rende osservabile e verificabile il confine senza cambiare i prodotti interni; adottata |

## 5. Specifica / soluzione

### 5.1 Catena osservabile

La forma del comando e l'ordine dei sorgenti restano invariati:

```text
talec algebra.tale matematica.tale calcolo.tale applicazione.tale -o programma
```

La catena a quattro unità diventa:

```text
4 sorgenti TALE → 3 TALI + 4 TALO → TALP v1 → Mach-O
```

Lo stadio di pacchettamento riceve quattro coppie `(TALO, dimensione)`, applica
la classificazione completa di PNT-0340 e richiede una occorrenza di ciascuna
classe. Produce quindi l'esatta codifica TALP v1 di PNT-0341, conservando
l'ordine dei record ricevuti. A parità di quattro ingressi ordinati, l'uscita è
deterministica.

L'invocazione comune usa il testimone stabile non topologico `calcolo`,
`applicazione`, `algebra`, `matematica`. Per gli oggetti canonici PNT-0339 esso
produce byte per byte `PacchettoOggettiDiamanteCanone()` di PNT-0341.

### 5.2 Confine del collegatore

Il collegatore pubblico riceve soltanto `(TALP, dimensione)`. Lo stadio Seed:

1. valida magia, versione, quantità e byte riservato;
2. legge le quattro lunghezze non nulle;
3. verifica che la fine calcolata coincida con la dimensione dichiarata;
4. estrae i quattro TALO senza interpretare separatori;
5. applica classificazione, unicità e normalizzazione PNT-0340;
6. produce il Mach-O deterministico PNT-0339.

Il coordinatore ospite può verificare esclusivamente che l'uscita dello stadio
precedente dichiari il formato atteso; non calcola lunghezze, offset, classi o
ordine semantico.

### 5.3 Prodotti conservabili e diagnostiche

Con `--conserva-prodotti-modulari`, i sette file PNT-0436 restano invariati e si
aggiunge `oggetti.talp`, di 1.144 byte nel caso canonico. Il contenitore include
i quattro TALO completi: non li sostituisce come prodotti della compilazione
separata.

Un TALO estraneo, troncato, alterato, duplicato o una classe mancante prima del
pacchettamento produce `TALE-E-TALELD-INTERFACCIA-OGGETTI-001`. Un TALP con
intestazione, lunghezze, consumo o payload invalidi produce
`TALE-E-TALELD-INTERFACCIA-PACCHETTO-001`. Non viene emesso un risultato
parziale.

## 6. Proprietà

- il collegatore pubblico riceve un solo TALP v1 e non quattro TALO esterni;
- il pacchetto è prodotto da Seed e consumato da Seed;
- i tre TALI e i quattro TALO restano distinti e byte-identici al canone;
- `oggetti.talp` è conservabile e riproducibile;
- troncamenti, code, lunghezze incoerenti, duplicati e payload corrotti sono
  rifiutati nello stadio Seed;
- il Mach-O pre-firma resta byte-identico a PNT-0339;
- le invocazioni da una a tre unità restano compatibili;
- non viene definito alcun nuovo profilo pubblico.

## 7. Verifica

1. Confrontare il pacchetto prodotto dal nuovo stadio con
   `PacchettoOggettiDiamanteCanone()` e con la codifica PNT-0341 costruita
   dall'oracolo.
2. Eseguire separatamente produttore e consumatore TALP sulla macchina Seed.
3. Verificare intestazione, quattro lunghezze, payload completi e consumo esatto.
4. Provare TALO duplicati, alterati e troncati nel produttore.
5. Provare magia, versione, conteggio, riservato, lunghezze nulle o incoerenti,
   troncamento, coda e payload corrotto nel consumatore.
6. Ripetere due invocazioni comuni, confrontare gli otto prodotti conservati e
   il Mach-O pre-firma, quindi firmare ed eseguire con uscita `42`.
7. Rieseguire PNT-0340, PNT-0341 e PNT-0428…0436.

| Evidenza | Dimensione / impronta |
| --- | --- |
| Produttore pubblico dei quattro TALO | 8.003 byte; SHA-256 `ae514beede148b21de78e778297d1cf4ddda8d3c0d5320bde6e2a36e4b95b84a` |
| Consumatore pubblico TALP v1 | 13.148 byte; SHA-256 `b6b0d30b5fddce43dfcc5a6ff02e6f1eb7f836c663e1fc2d452434416d5855f0` |
| `oggetti.talp` canonico | 1.144 byte; SHA-256 `4d8ea743c0c8f941fce452985bfa6d787fd6c8a2d386e27bdb80198335944aa5` |
| Mach-O pre-firma | 20.480 byte; SHA-256 `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: adattatore ↔ `src/seed/talec-interfaccia-pubblica.seed`;
formato e consumatore Accettato ↔ `src/seed/taleld-pacchetto-oggetti.seed`;
generatore ↔ `strumenti/seed-emit-strutturato.py`; comando ↔
`strumenti/talec.py`; prove ↔
`strumenti/verifica-interfaccia-pubblica-tale.py` e
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Chiamare “fusione” la perdita dei confini modulari | Il pacchetto contiene quattro TALO completi e i sette prodotti precedenti restano conservabili |
| Costruire implicitamente TALP nell'ospite | Produttore Seed separato e confronto con il canone Accettato |
| Accettare un pacchetto con coda o payload ambiguo | Dimensione finale esatta e quattro lunghezze esplicite |
| Nascondere un errore TALO dentro il contenitore | Classificazione completa prima e dopo la serializzazione |
| Confondere TALP v1 con le capacità parametriche successive | Versione e quantità restano quelle chiuse di PNT-0341 |

## 9. Evoluzione e compatibilità

PNT-0438 integra il conteggio parametrico TALP v2 di PNT-0342 e sostituisce
questo confine nella sola invocazione comune. La presente candidata resta una
regressione esplicita di TALP v1 insieme al prodotto Accettato PNT-0341; le
capacità da una a tre unità non vengono ricodificate in TALP v1.

## 10. Profili

Non viene definito alcun nuovo profilo pubblico. TALP v1 è il formato Accettato
da PNT-0341, qui soltanto integrato nell'invocazione comune candidata.

## 11. Riferimenti

- [PNT-0340](PNT-0340-ordine-oggetti-indipendente.md)
- [PNT-0341](PNT-0341-pacchetto-oggetti-talo.md)
- [PNT-0436](PNT-0436-ordine-talo-indipendente-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
