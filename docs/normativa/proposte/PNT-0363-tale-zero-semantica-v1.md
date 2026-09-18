---
pnt: 0363
titolo: "TALE-0 semantica v1"
stato: Bozza
tipo: Standard
creata: 2026-08-16
aggiornata: 2026-08-26
autori:
  - Giacomo Picchiarelli
discussione: null
sostituisce: null
sostituita_da: null
richiede:
  - 0001
  - 0013
  - 0361
  - 0362
grado: G2
---

# PNT-0363 — TALE-0 semantica v1

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0363 |
| Titolo | TALE-0 semantica v1 |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-16 / 2026-08-26 |
| Discussione | — |
| Sostituisce / sostituita da | — |
| Richiede | PNT-0001, PNT-0013, PNT-0361, PNT-0362 |
| Grado | G2 |
| Stato attuativo | Forma testuale completa nell'oracolo; `T0Z1` PNT-0365/0367/0372…0392 nel prodotto Seed, inclusi prodotti diretti, parametri, legami locali, composizione fra chiamate, riuso, ricomposizione, ventaglio condizionale e risultato d'errore interprocedurali; T0K1 resta oracolo storico |

## 2. Abstract

La proposta introduce una TALE-0 centrale e versionata che rappresenta il
significato sorgente risolto. Contiene modulo, dichiarazioni, funzioni o
procedure, parametri, tipi, letterali, riferimenti risolti, operazioni,
applicazioni, alternative ed effetti. Non contiene blocchi di base, salti,
registri, pila, indirizzi o istruzioni AArch64.

## 3. Motivazione

Le forme `T0F1`…`T0W1` hanno reso verificabili incrementi verticali, ma non
costituiscono ancora un albero semantico unico. Una forma centrale evita che
ogni capacità definisca una TALE-0 privata e separa definitivamente significato
sorgente e calcolo eseguibile.

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Nessuna; unifica la rappresentazione delle capacità semantiche |
| Proprietà del compilatore | Uscita tipata, risolta e indipendente dalla superficie e dalla piattaforma |
| Avvicinamento a `talec` in TALE | Stabilisce il prodotto autonomo della futura parte anteriore |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Promuovere una forma T0 storica | Le forme sono specializzate per profilo; respinta |
| Usare RIM1 | Rappresenta esecuzione e non semantica sorgente; respinta |
| Includere provenienza e dettagli macchina nello stesso nodo | Confonderebbe responsabilità; respinta |
| Albero semantico comune versionato | Minimo confine stabile; proposta |

## 5. Specifica / soluzione

### 5.1 Documento

Il documento iniziale dichiara `formato: TALE-0-semantica-v1` e contiene un
modulo con elenco ordinato di dichiarazioni. La serializzazione candidata è
testuale UTF-8, con chiavi ordinate e senza spazi non significativi; PNT-0365
propone separatamente la codifica binaria `T0Z1`.

### 5.2 Dichiarazioni

Ogni dichiarazione contiene forma (`funzione` o `procedura`), nome, parametri
tipati, tipo del risultato, insieme canonico degli effetti e corpo. I nomi
pubblici restano utili a diagnostica e collegamento, ma i riferimenti interni
sono risolti.

### 5.3 Espressioni iniziali

| Forma | Campi semantici |
| --- | --- |
| letterale | tipo e valore |
| riferimento | tipo, categoria del legame e indice |
| operazione | operatore, tipo e operandi ordinati |
| applicazione | dichiarazione risolta, firma, argomenti e tipo |
| alternativa | condizione logica, ramo vero, ramo falso e tipo comune |

La sottrazione iniziale è marcata `sottrazione_controllata`; la prova che la
rende definita appartiene all'analisi semantica, non alla generazione AArch64.

### 5.4 Esclusioni

TALE-0 non contiene blocchi di base, archi, temporanei, disposizione dei
quadri, registri, scostamenti, codifiche macchina o sezioni TALO. Non incorpora
il testo naturale come fonte del significato dopo la risoluzione.

## 6. Proprietà

Forma deterministica, tipata, risolta, indipendente dalla piattaforma e
abbassabile in più RI. La codifica binaria candidata `T0Z1` di PNT-0365,
estesa dai profili PNT-0367 e PNT-0372…0392, copre il primo sottoinsieme di
prodotto, il legame composto, fino a tre legami interi risolti usati nelle
componenti e risultati di chiamate composte o di procedure distinte, conservati,
condivisi, ricomposti, instradati in rami esclusivi o usati direttamente; il
profilo chiuso PNT-0392 aggiunge `Risultato[Intero,Intero]`, costruzione e
recupero espliciti. Memoria e somme generali restano assenti.

## 7. Verifica

1. Due analisi dello stesso sorgente producono byte identici.
2. Nessun riferimento resta affidato alla ricerca per nome locale.
3. Ogni applicazione conserva firma e tipo.
4. Funzione e insieme degli effetti sono osservabili.
5. L'abbassamento in RI conserva il risultato 55 del canone.

## 8. Rischi e interazioni

Le forme T0 storiche restano evidenze dei candidati che le hanno introdotte.
Non vengono rinominate né dichiarate sostituite finché questa Bozza non
attraversa il processo.

## 9. Evoluzione e compatibilità

Nuove forme semantiche sono additive se un consumatore può rifiutarle in modo
deterministico. Cambi incompatibili richiedono una nuova versione.

## 10. Profili

Comune a tutti i dialetti; ogni profilo restringe le forme e gli effetti
ammessi senza reinterpretarli.

## 11. Domande aperte

1. Provenienza separata per la codifica binaria candidata.
2. Identità serializzata dei tipi nominali.
3. Forma di tipi prodotto, somma ed errori.

## 12. Riferimenti

PNT-0001 §50.5; PNT-0318…0328, PNT-0350, PNT-0361, PNT-0362,
PNT-0365, PNT-0367 e PNT-0372…0392 (Bozze).
