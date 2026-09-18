---
pnt: 0439
titolo: "Grafo da metadati nell'invocazione comune"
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
  - 0340
  - 0342
  - 0343
  - 0414
  - 0435
  - 0438
grado: G2
---

# PNT-0439 — Grafo da metadati nell'invocazione comune

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0439 |
| Titolo | Grafo da metadati nell'invocazione comune |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-09-01 / 2026-09-01 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0004, PNT-0005, PNT-0013, PNT-0316, PNT-0339, PNT-0340, PNT-0342, PNT-0343, PNT-0414, PNT-0435, PNT-0438 |
| Grado | G2 |
| Stato attuativo | Attuata e verificata come candidata; resta Bozza normativa |

## 2. Abstract

La proposta integra il prodotto Accettato PNT-0343 nel consumatore TALP v2
dell'invocazione comune. Per il solo diamante chiuso a quattro TALO, i ruoli
non sono più stabiliti dal confronto iniziale con un catalogo di oggetti
completi: vengono derivati dalle definizioni e dagli importi nelle sezioni
`SIMBOLI` e `STRINGHE`, normalizzati e infine autenticati dal collegatore
canonico.

Il formato TALP v2, il comando, il numero dei prodotti e la classe di programmi
restano invariati. Non viene introdotto alcun profilo.

## 3. Motivazione

PNT-0438 rende concreto un unico confine TALP v2 per gli insiemi PNT-0342, ma
nel caso `N=4` il consumatore continua a riconoscere i ruoli confrontando gli
oggetti completi. Il prodotto PNT-0343 esiste già in Seed e deriva lo stesso
diamante dai metadati TALO, ma resta fuori dal percorso invocabile da sorgenti.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna: resta il diamante chiuso PNT-0339 già esprimibile |
| Nuova proprietà del compilatore | Il piano del collegamento pubblico `N=4` è derivato dai metadati TALO prima dell'autenticazione integrale |
| Avvicinamento a `talec` in TALE | Un prodotto Seed già separato entra nella catena reale e riduce la conoscenza incorporata nell'adattatore pubblico |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Conservare il confronto integrale come classificatore iniziale | Lascia PNT-0343 fuori dalla catena comune; respinta |
| Modificare TALP v2 aggiungendo una tabella del grafo | Cambierebbe il formato Accettato PNT-0342; respinta |
| Applicare PNT-0343 anche a `N=2` e `N=3` | Estenderebbe il dominio chiuso della proposta; respinta |
| Derivare in Python importi e definizioni | Sposterebbe semantica del linker nell'ospite; respinta |
| Comporre il consumatore TALP e il prodotto Seed PNT-0343 | Mantiene formato e classe di programmi; adottata |

## 5. Specifica / soluzione

### 5.1 Confine osservabile

La catena a quattro sorgenti diventa:

```text
4 sorgenti → 3 TALI + 4 TALO → TALP v2 N=4
           → ruoli da SIMBOLI/STRINGHE → validazione integrale → Mach-O
```

Il pacchetto resta lungo 1.144 byte e conserva l'ordine ricevuto. Il
consumatore estrae i quattro TALO soltanto dopo aver validato intestazione,
tabella delle lunghezze, intervalli e consumo esatto.

### 5.2 Derivazione e autenticazione

Per `N=4`, ogni oggetto passa prima `ValidaMetadatiTalo` e
`RuoloGrafoDaMetadati` di PNT-0343. Somma e prodotto dei ruoli devono essere
rispettivamente `10` e `24`, quindi algebra, matematica, calcolo e principale
devono comparire esattamente una volta.

Solo dopo questa derivazione l'adattatore applica la validazione integrale
preesistente e invoca `TaleldGrafoDaMetadati`. Una modifica del codice con CRC
ricalcolato può quindi conservare il ruolo metadato, ma non supera
l'autenticazione finale e produce la diagnostica pubblica del pacchetto.

Per `N=2` e `N=3` il consumatore continua a invocare
`TaleldPacchettoParametrico`: PNT-0343 non norma quei grafi.

### 5.3 Compatibilità

- nessun argomento o selettore pubblico nuovo;
- nessun nuovo artefatto: il consumatore SeedBC pubblico esistente viene
  rigenerato includendo PNT-0343;
- `oggetti.talp`, TALI, TALO e Mach-O restano byte-identici;
- TALP v1 e i collegatori diretti restano regressioni esplicite;
- il coordinatore ospite continua soltanto a trasferire i prodotti fra gli
  stadi Seed.

## 6. Proprietà

- la posizione del TALO nel pacchetto non determina il ruolo;
- il ruolo `N=4` deriva da nomi, importi e definizioni TALO;
- ogni lettura variabile resta delimitata prima dell'uso;
- l'identità completa non è usata per costruire il piano, ma resta necessaria
  per autenticare l'insieme chiuso;
- metadati malformati, ruoli duplicati, insiemi incompleti e codice mutato sono
  rifiutati con diagnostica TFD1 pubblica;
- `N=2` e `N=3` non cambiano;
- non vengono aggiunti profili, formati, parole riservate o dipendenze ospiti.

## 7. Verifica

1. Confrontare pacchetto e Mach-O prima e dopo l'integrazione, byte per byte.
2. Provare ordine canonico, inverso e non topologico dei quattro TALO.
3. Dimostrare che ogni ruolo `1…4` deriva da `SIMBOLI`/`STRINGHE`.
4. Corrompere indici, terminatori, descrittori, importi e definizioni.
5. Mutare il codice, ricalcolare il CRC, conservare il ruolo e verificare il
   rifiuto dell'autenticazione finale.
6. Eseguire produttore e consumatore sulla macchina Seed e ottenere `42`.
7. Rieseguire PNT-0342, PNT-0343 e PNT-0435…0438.

| Evidenza | Dimensione / impronta SHA-256 |
| --- | --- |
| Produttore pubblico TALP v2 con classificazione metadati `N=4` | 12.470 byte / `de3633491202b40a0f4471de0d9d58a1f7db4c4706f9da009d052996919a6f2e` |
| Consumatore pubblico TALP v2 con grafo PNT-0343 | 20.614 byte / `73a27997d565d6ea05cb15c26005559021145ae6a28d6218d2266c2542d3a7e7` |
| TALP v2 `N=4` invariato | 1.144 byte / `608c7bae8914a1ab281d1a9820d6e7eaad385da7bd4f1f38326eb28894561bef` |
| Mach-O pre-firma `N=4` invariato | 20.480 byte / `a771c88d506dc309dc0d7ddf6c96d6100d3984b4a08ed44f1017b2f6ca02a7b6` |

Collegamenti: derivazione Accettata ↔
`src/seed/taleld-grafo-metadati.seed`; adattatore ↔
`src/seed/talec-interfaccia-pubblica.seed`; generatore ↔
`strumenti/seed-emit-strutturato.py`; prove ↔
`strumenti/verifica-interfaccia-pubblica-tale.py` e
`strumenti/prova-talec-interfaccia-pubblica-vm.py`.

## 8. Rischi e interazioni

| Rischio | Mitigazione |
| --- | --- |
| Scambiare derivazione per fiducia nei soli nomi | La validazione integrale resta un secondo confine obbligatorio |
| Leggere un TALO ostile durante la classificazione | PNT-0343 valida intestazione, descrittori e intervalli prima dei record |
| Estendere implicitamente il grafo | L'integrazione è limitata a TALP v2 `N=4` e al diamante PNT-0339 |
| Duplicare la semantica nell'adattatore | L'adattatore richiama le procedure Seed Accettate PNT-0343 |
| Confondere la Bozza con il canone | Stato e prove distinguono PNT-0439 da PNT-0343 Accettata |

## 9. Evoluzione e compatibilità

PNT-0440 integra successivamente l'ordinamento topologico deterministico
PNT-0344, riusando i metadati già estratti senza creare un selettore di profilo
o cambiare retroattivamente TALP v2.

## 10. Profili

Non viene definito alcun nuovo profilo. La proposta porta nel comando comune
il solo grafo chiuso già normato da PNT-0343.

## 11. Riferimenti

- [PNT-0339](PNT-0339-grafo-diamante-moduli.md)
- [PNT-0342](PNT-0342-pacchetto-talo-parametrico.md)
- [PNT-0343](PNT-0343-grafo-derivato-metadati-talo.md)
- [PNT-0438](PNT-0438-pacchetto-talo-parametrico-invocazione-comune.md)
- [`policy-evidenze.md`](../../agentic/policy-evidenze.md)
