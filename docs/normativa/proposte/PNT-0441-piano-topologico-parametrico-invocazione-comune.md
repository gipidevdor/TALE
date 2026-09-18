---
pnt: 0441
titolo: "Piano topologico parametrico nell'invocazione comune"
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
  - 0337
  - 0339
  - 0342
  - 0345
  - 0414
  - 0438
  - 0440
grado: G2
---

# PNT-0441 — Piano topologico parametrico nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0441 |
| Titolo | Piano topologico parametrico nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0329, PNT-0337, PNT-0339, PNT-0342, PNT-0345, PNT-0414, PNT-0438, PNT-0440 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta integra il pianificatore topologico parametrico Seed Accettato
PNT-0345 nel produttore e nel consumatore TALP v2 dell'invocazione comune. Lo
stesso algoritmo valida definizioni e importi e produce il piano per `N=2`,
`N=3` e `N=4`; il conteggio seleziona soltanto uno dei tre emettitori già
verificati e non classifica i nodi prima del piano.

Formato TALP v2, comando, prodotti e classi di programmi restano invariati.
Non viene introdotto alcun profilo.

## 3. Motivazione

PNT-0440 applica il piano topologico ai quattro TALO del diamante, ma conserva
due percorsi distinti per i pacchetti a due e tre oggetti. PNT-0345 possiede
già un solo algoritmo Seed parametrico sui tre conteggi e instrada gli
emettitori PNT-0329, PNT-0337 e PNT-0339 dopo la pianificazione.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: restano i tre insiemi chiusi PNT-0342 già esprimibili |
| Nuova proprietà del compilatore | Il percorso pubblico usa un solo pianificatore topologico deterministico per ogni TALP v2 con `N=2…4` |
| Avvicinamento a `talec` in TALE | Rimuove dall'adattatore la scelta fra pianificazione specializzata e classificazione iniziale, portando nel percorso reale il prodotto Seed parametrico |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare classificazione per contenuto per `N=2` e `N=3` | Mantiene due semantiche iniziali nello stesso comando; respinta |
| Ricostruire il piano nella coordinazione Python | Sposterebbe semantica del collegatore nell'ospite; respinta |
| Integrare subito il parser TALP topologico PNT-0346 | Fonderebbe in questo incremento anche il confine pacchetto/piano successivo; respinta |
| Estrarre i TALO come oggi e invocare PNT-0345 per `N=2…4` | Unifica la pianificazione senza cambiare il formato né anticipare PNT-0346; adottata |

## 5. Specifica / soluzione

### 5.1 Confine osservabile

I tre percorsi modulari diventano:

```text
2…4 sorgenti → TALI + TALO autonomi → TALP v2 N=2…4
             → piano topologico parametrico dai metadati
             → autenticazione integrale → emettitore verificato → Mach-O
```

Il pacchetto conserva l'ordine d'ingresso e le dimensioni canoniche di 450,
677 o 1.144 byte. L'interfaccia pubblica continua a validarne magia, versione,
campi riservati, conteggio, lunghezze e consumo esatto prima di estrarre TALO.

### 5.2 Pianificazione e autenticazione

Il produttore invoca `PianoTopologicoParametrico` con il conteggio effettivo e
con coppie vuote negli slot oltre `N`. Il piano deve avere stato `1`, dichiarare
lo stesso conteggio e contenere una permutazione topologica completa. Solo dopo
questa fase l'adattatore applica l'autenticazione integrale dell'insieme chiuso
PNT-0342.

Il consumatore estrae i soli oggetti attivi e invoca
`TaleldDaPianoParametrico`. La procedura Accettata riproduce il piano e
instrada, in base al solo conteggio, gli emettitori PNT-0329, PNT-0337 o
PNT-0339. La validazione integrale specifica dell'emettitore resta obbligatoria:
un grafo valido non autorizza un oggetto alterato o estraneo ai tre insiemi.

Gli adattatori specializzati PNT-0439 e PNT-0440 restano regressioni dirette;
non sono più il percorso selezionato dal consumatore comune.

### 5.3 Compatibilità

- nessun argomento, selettore o profilo pubblico nuovo;
- nessun nuovo artefatto: vengono rigenerati i due SeedBC pubblici TALP v2;
- TALI, TALO, TALP v2 e Mach-O restano byte-identici;
- gli slot oltre `N` sono vuoti e non vengono osservati dal pianificatore;
- il coordinatore ospite continua soltanto a trasferire prodotti fra stadi
  Seed.

## 6. Proprietà

- un solo algoritmo Seed pianifica `N=2`, `N=3` e `N=4`;
- definizioni duplicate, importi assenti o ambigui e cicli sono rifiutati;
- lo spareggio fra nodi pronti è lessicografico e deterministico;
- l'ordine fisico dei TALO non determina il piano né il Mach-O;
- l'autenticazione integrale dei tre insiemi PNT-0342 resta obbligatoria;
- il solo conteggio seleziona uno degli emettitori Accettati esistenti;
- non vengono aggiunti profili, formati, parole riservate o dipendenze ospiti.

## 7. Verifica

1. Verificare i piani pubblici attesi per ingressi non topologici:
   `[1,2,1,0]`, `[1,3,1,2,0]` e `[1,4,2,3,0,1]` secondo gli ordini di prova.
2. Confrontare per ciascun conteggio il collegatore pubblico, il collegatore
   PNT-0345 e l'emettitore storico byte per byte.
3. Verificare permutazioni fisiche dei tre insiemi e il medesimo Mach-O.
4. Rifiutare definizioni duplicate, importi irrisolti o ambigui e cicli.
5. Mutare codice con controllo ricalcolato, conservare un piano valido e
   verificare il rifiuto dell'autenticazione finale.
6. Eseguire produttore e consumatore sulla macchina Seed per `N=2…4` e
   ottenere stato 42.
7. Rieseguire PNT-0342…0345 e PNT-0438…0440.

| Evidenza | Dimensione / impronta SHA-256 |
| --- | --- |
| Produttore pubblico TALP v2 con piano parametrico | 14.560 byte / `cdb873ec558358390116cf3f22bb41b03634337bdc51318fe07c7d1382af2b78` |
| Consumatore pubblico TALP v2 con PNT-0345 | 21.433 byte / `4ffcaef5e6de0ea03e8a93ab7faef1bc5e1e7e58dc930a2422265b0fb2fa7560` |
| TALP v2 `N=2` invariato | 450 byte / `07c047c1010069ac16e00bd580752e56bd30dc63b5bf53b29cb0c3b80f82d7e4` |
| TALP v2 `N=3` invariato | 677 byte / `618fdd05d2315ff18002b09d843c69076bd1cc01ad63c2028a847d8ba74606f4` |
| TALP v2 `N=4` invariato | 1.144 byte / `608c7bae8914a1ab281d1a9820d6e7eaad385da7bd4f1f38326eb28894561bef` |
| Mach-O pre-firma `N=2` invariato | 20.480 byte / `3987b2a97297c33b8bf1151059a33a7427db9d114c19ee5426408bdab39db443` |
| Mach-O pre-firma `N=3` invariato | 20.480 byte / `e7af9c5e71997dd8e9348cffa993623228c079150c4b8202d14ad384af3b1e3b` |
| Mach-O pre-firma `N=4` invariato | 20.480 byte / `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: pianificatore ed emettitore Accettati ↔
`src/seed/taleld-piano-parametrico.seed`; adattatore ↔
`src/seed/talec-interfaccia-pubblica.seed`; generatore ↔
`strumenti/seed-emit-strutturato.py`; prove ↔
`strumenti/verifica-interfaccia-pubblica-tale.py` e
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Confondere un piano valido con un oggetto autenticato | Il confronto integrale resta un secondo confine obbligatorio |
| Leggere slot oltre il conteggio | `N` è validato prima dei cicli; gli slot residui sono coppie vuote |
| Reintrodurre ruoli nel piano | La pianificazione usa soltanto definizioni, importi e nomi TALO |
| Anticipare PNT-0346 | Il parser TALP topologico Accettato non entra ancora nel percorso pubblico |
| Confondere la Bozza con il canone | Stato e prove distinguono PNT-0441 da PNT-0345 Accettata |

## 9. Evoluzione e compatibilità

Il passo successivo può integrare PNT-0346 e affidare a un solo prodotto Seed
il confine `TALP v2 → oggetti → piano`, conservando diagnostica pubblica,
autenticazione finale e artefatti correnti.

## 10. Profili

Non viene definito alcun nuovo profilo. I tre insiemi modulari PNT-0342
convergono sullo stesso pianificatore e restano distinti soltanto negli
emettitori Accettati selezionati dal conteggio.

## 11. Riferimenti

- [PNT-0329](PNT-0329-collegamento-due-oggetti-talo.md)
- [PNT-0337](PNT-0337-collegamento-tre-moduli-due-interfacce.md)
- [PNT-0339](PNT-0339-grafo-diamante-moduli.md)
- [PNT-0342](PNT-0342-pacchetto-talo-parametrico.md)
- [PNT-0345](PNT-0345-piano-topologico-parametrico.md)
- [PNT-0346](PNT-0346-pacchetto-talo-topologico.md)
- [PNT-0440](PNT-0440-ordinamento-topologico-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
