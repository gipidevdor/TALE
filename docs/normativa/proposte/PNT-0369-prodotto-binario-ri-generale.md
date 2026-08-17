---
pnt: 0369
titolo: "Prodotto binario nella RI generale"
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
  - 0364
  - 0366
grado: G2
---

# PNT-0369 — Prodotto binario nella RI generale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0369 |
| Titolo | Prodotto binario nella RI generale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0364, PNT-0366 |
| Grado | G2 |
| Stato attuativo | Candidato completo da RIG1 validata ad AArch64/TALO e Mach-O sulla macchina Seed; uscita 42 |

## 2. Abstract

La proposta aggiunge alla RI generale il tipo locale
`Prodotto[Intero,Intero]`, la costruzione immutabile di due componenti e la
proiezione statica dell'indice zero o uno. Il valore non è un puntatore e non
introduce memoria osservabile. Sintassi sorgente, TALE-0, firme di procedura e
trasferimento del prodotto fra blocchi restano fuori dal profilo iniziale.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Trasformazioni RI che conservano due risultati correlati e li consumano separatamente |
| Proprietà del compilatore | Costruzione, tipizzazione, serializzazione e disposizione di un valore composto non scalare |
| Avvicinamento a `talec` in TALE | Parser e verificatori necessitano risultati strutturati prima delle varianti di errore |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Riutilizzare il vettore compatto PNT-0324 | Confonde un aggregato sorgente con il sistema dei tipi RI; respinta |
| Conservare due scalari senza un tipo composto | Non verifica che i risultati restino correlati; respinta |
| Rappresentare la coppia tramite puntatore | Introduce identità, durata e alias non necessari; respinta |
| Prodotto locale privo di identità | Esplicito, tipabile e abbassabile per copia; proposta |

## 5. Specifica / soluzione

`forma_prodotto` riceve due valori `Intero` locali e definisce un
`Prodotto[Intero,Intero]`. `componente_prodotto` riceve quel prodotto, un indice
immediato `0` o `1`, e definisce un `Intero`. La costruzione conserva l'ordine;
la proiezione fuori dominio è invalida, non totalizzata con un ripiego.

RIG1 assegna i codici seguenti senza cambiare firma o record:

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 13 | `forma_prodotto` | destinazione `u16`, tipo `u8 = 3`, sinistro `u16`, destro `u16` |
| 14 | `componente_prodotto` | destinazione `u16`, tipo `u8 = 1`, prodotto `u16`, indice `u8` |

Il backend conserva la prima componente nella cella primaria del valore e la
seconda in un'area complementare del frame, presente soltanto nelle procedure
che costruiscono prodotti. Entrambe sono copie per valore. Il limite candidato
resta sedici valori virtuali; la dimensione aggiuntiva è una risorsa interna e
non un ABI per prodotti.

## 6. Proprietà

Il prodotto è immutabile, locale a un blocco, privo di identità e alias. Non può
essere parametro o risultato di procedura, argomento di chiamata o blocco, né
attraversare un arco. Non sono definiti annidamento, eterogeneità, uguaglianza,
layout pubblico o sintassi TALE. Queste esclusioni impediscono di confondere il
primo valore composto RI con un sistema generale di aggregati.

## 7. Verifica

Il vettore `prodotto-binario-ri.json` costruisce `(20, 22)`, proietta entrambe
le componenti, le somma e termina con `42`. La RIG1 canonica misura 95 byte e
il TALO 316 byte. Oracolo e prodotto Seed coincidono byte per byte; backend e
collegatore eseguiti sulla macchina Seed producono un Mach-O pre-firma da
20.480 byte, il cui eseguibile firmato termina con 42. Tipo di costruzione,
indice e operando di proiezione illeciti sono rifiutati; un frame composto non
rappresentabile è classificato come limite di risorsa.

## 8. Rischi e interazioni

La disposizione a due aree è interna al backend e non costituisce ABI. Il
profilo riserva spazio complementare per tutti i valori virtuali della sola
procedura che costruisce almeno un prodotto: è semplice e verificabile, ma non
è una strategia di allocazione definitiva. PNT-0364, PNT-0366 e questa proposta
restano Bozze; nessuna capacità viene aggiunta al canone Accettato.

## 9. Evoluzione e compatibilità

PNT-0370 propone separatamente una somma con discriminante esplicito e analisi
totale dei casi. PNT-0371 propone il collegamento ristretto dalla coppia
sorgente al prodotto locale; PNT-0372 ne migra la parte anteriore nella catena
Seed, PNT-0373 aggiunge il primo prodotto nominato eliminabile e PNT-0374 ne
conserva un riuso locale condiviso. Prima di
trasportare prodotti fra blocchi o
procedure occorre un contratto separato per copie multiple e ABI. RIM1 resta
invariata.

## 10. Profili

Una sola forma `Prodotto[Intero,Intero]`, locale al blocco; indici statici zero
e uno; nessun annidamento, parametro, risultato, chiamata o arco composto; al
massimo sedici valori virtuali per procedura e, quando esiste un prodotto,
`2 × valori + parametri ≤ 15` per restare nella portata immediata del frame.

## 11. Domande aperte

1. Trasferimento di prodotti fra blocchi con copie multiple.
2. ABI e sintassi sorgente per valori composti.
3. Prodotti annidati o eterogenei.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0364, PNT-0366 e PNT-0369…0374 (Bozze);
`docs/agentic/policy-evidenze.md`.
