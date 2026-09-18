---
pnt: 0440
titolo: "Ordinamento topologico nell'invocazione comune"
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
  - 0339
  - 0342
  - 0343
  - 0344
  - 0414
  - 0435
  - 0439
grado: G2
---

# PNT-0440 — Ordinamento topologico nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0440 |
| Titolo | Ordinamento topologico nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0339, PNT-0342, PNT-0343, PNT-0344, PNT-0414, PNT-0435, PNT-0439 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta integra il pianificatore Seed Accettato PNT-0344 nel produttore e
nel consumatore TALP v2 dell'invocazione comune. Per il solo insieme chiuso a
quattro TALO, definizioni e importi costruiscono un piano topologico stabile;
i rami pronti sono ordinati lessicograficamente e cicli, definizioni duplicate
o importi irrisolti sono rifiutati prima dell'autenticazione integrale.

Il formato TALP v2, il comando, il numero dei prodotti e la classe di programmi
restano invariati. Non viene introdotto alcun profilo.

## 3. Motivazione

PNT-0439 porta i metadati TALO nel percorso reale, ma continua a ridurre il
diamante a quattro ruoli storici. PNT-0344 possiede già in Seed l'algoritmo che
risolve le dipendenze e ordina i nodi senza catalogo di nomi, ma il comando
pubblico non lo invoca ancora.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: resta il diamante chiuso PNT-0339 già esprimibile |
| Nuova proprietà del compilatore | Il collegatore pubblico `N=4` costruisce e applica un piano topologico deterministico, rilevando gli stalli ciclici |
| Avvicinamento a `talec` in TALE | Il pianificatore generale rispetto a nomi e adiacenze entra nella catena reale e sostituisce la classificazione iniziale a ruoli incorporati |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare i quattro ruoli PNT-0343 nel percorso comune | Lascia PNT-0344 isolata dal comando; respinta |
| Ordinare i TALO nella coordinazione Python | Sposterebbe semantica del collegatore nell'ospite; respinta |
| Scrivere il piano dentro TALP v2 | Cambierebbe il formato Accettato PNT-0342; respinta |
| Applicare subito il piano parametrico PNT-0345 | Anticiperebbe il passo normativo successivo e allargherebbe il confine; respinta |
| Comporre TALP v2 `N=4` e il pianificatore Seed PNT-0344 | Mantiene invariati formato, comando e prodotti; adottata |

## 5. Specifica / soluzione

### 5.1 Confine osservabile

La catena a quattro sorgenti diventa:

```text
4 sorgenti → 3 TALI + 4 TALO → TALP v2 N=4
           → piano topologico da SIMBOLI/STRINGHE
           → autenticazione integrale → Mach-O
```

Il pacchetto resta lungo 1.144 byte e conserva l'ordine ricevuto. Il
consumatore estrae i quattro TALO soltanto dopo avere validato intestazione,
tabella delle lunghezze, intervalli e consumo esatto.

### 5.2 Pianificazione e autenticazione

Per `N=4`, produttore e consumatore invocano `PianoTopologicoQuattro` di
PNT-0344. Lo stato del piano deve essere `1`; gli altri quattro byte sono gli
indici d'ingresso in ordine topologico. La scelta fra nodi pronti dipende dal
nome della definizione e non dalla posizione nel pacchetto.

Solo dopo la pianificazione l'adattatore applica la validazione integrale del
diamante chiuso. Il consumatore invoca quindi `TaleldGrafoTopologico`, che
applica il piano e conserva l'emissione Mach-O chiusa prevista da PNT-0344.
Una rinomina coerente può dunque produrre un piano valido ma non supera ancora
l'autenticazione finale del prodotto chiuso.

Per `N=2` e `N=3` resta `TaleldPacchettoParametrico`: il piano parametrico è
normato separatamente da PNT-0345 e non viene anticipato qui.

### 5.3 Compatibilità

- nessun argomento, selettore o profilo pubblico nuovo;
- nessun nuovo artefatto: vengono rigenerati i due SeedBC pubblici TALP v2;
- TALI, TALO, TALP v2 e Mach-O restano byte-identici;
- PNT-0343 resta una regressione esplicita e una dipendenza del pianificatore;
- il coordinatore ospite continua soltanto a trasferire prodotti fra stadi Seed.

## 6. Proprietà

- il piano `N=4` è indipendente dall'ordine dei TALO nel pacchetto;
- importi e definizioni, non un catalogo di ruoli, determinano le adiacenze;
- lo spareggio fra rami pronti è lessicografico e deterministico;
- cicli, importi assenti o ambigui e definizioni duplicate sono rifiutati;
- ogni lettura variabile resta delimitata prima dell'uso;
- l'autenticazione integrale del diamante resta obbligatoria;
- `N=2` e `N=3` non cambiano;
- non vengono aggiunti profili, formati, parole riservate o dipendenze ospiti.

## 7. Verifica

1. Verificare il piano `[1,2,3,0,1]` per l'ordine pubblico non topologico
   `calcolo, principale, algebra, matematica`.
2. Provare cinque permutazioni e confrontare il Mach-O byte per byte.
3. Verificare direttamente il collegatore PNT-0344 e il nuovo adattatore TALP.
4. Costruire un'auto-dipendenza con CRC ricalcolato e ottenere TFD1.
5. Mutare il codice con CRC ricalcolato, conservare il piano e verificare il
   rifiuto dell'autenticazione finale.
6. Eseguire produttore e consumatore sulla macchina Seed e ottenere `42`.
7. Rieseguire PNT-0342…0344 e PNT-0435…0439.

| Evidenza | Dimensione / impronta SHA-256 |
| --- | --- |
| Produttore pubblico TALP v2 con piano `N=4` | 14.186 byte / `3497c280a1c3d79d41055b6f3fae02e144c3315bdd6f0d14c48e287a9e25f48f` |
| Consumatore pubblico TALP v2 con collegatore PNT-0344 | 22.238 byte / `034ee7de727aa308297e8c39e1bdbc851db6cea87800c8faac651a2a5c2918af` |
| TALP v2 `N=4` invariato | 1.144 byte / `608c7bae8914a1ab281d1a9820d6e7eaad385da7bd4f1f38326eb28894561bef` |
| Mach-O pre-firma `N=4` invariato | 20.480 byte / `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: pianificatore Accettato ↔
`src/seed/taleld-ordinamento-topologico.seed`; adattatore ↔
`src/seed/talec-interfaccia-pubblica.seed`; generatore ↔
`strumenti/seed-emit-strutturato.py`; prove ↔
`strumenti/verifica-interfaccia-pubblica-tale.py` e
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere un piano valido con un oggetto autenticato | Il confronto integrale resta un secondo confine obbligatorio |
| Rendere il piano dipendente dal pacchetto | Lo spareggio usa il nome della definizione, non l'indice d'ingresso |
| Confondere ciclo e importo assente | La risoluzione totale precede i quattro passi topologici |
| Anticipare la generalizzazione `N=2…4` | L'integrazione resta limitata a `N=4`; PNT-0345 è il passo successivo distinto |
| Confondere la Bozza con il canone | Stato e prove distinguono PNT-0440 da PNT-0344 Accettata |

## 9. Evoluzione e compatibilità

PNT-0441 propone il passo successivo: integra il piano topologico parametrico
PNT-0345 nei tre insiemi TALP v2 già pubblici, senza aggiungere un selettore di
profilo.

## 10. Profili

Non viene definito alcun nuovo profilo. La proposta porta nel comando comune
il pianificatore del solo grafo chiuso già normato da PNT-0344.

## 11. Riferimenti

- [PNT-0339](PNT-0339-grafo-diamante-moduli.md)
- [PNT-0342](PNT-0342-pacchetto-talo-parametrico.md)
- [PNT-0343](PNT-0343-grafo-derivato-metadati-talo.md)
- [PNT-0344](PNT-0344-ordinamento-topologico-grafo-talo.md)
- [PNT-0439](PNT-0439-grafo-metadati-invocazione-comune.md)
- [PNT-0441](PNT-0441-piano-topologico-parametrico-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
