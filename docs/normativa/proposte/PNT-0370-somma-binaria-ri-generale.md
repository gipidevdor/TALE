---
pnt: 0370
titolo: "Somma binaria e analisi totale nella RI generale"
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
  - 0368
grado: G2
---

# PNT-0370 — Somma binaria e analisi totale nella RI generale

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-0370 |
| Titolo | Somma binaria e analisi totale nella RI generale |
| Stato | Bozza |
| Tipo | Standard |
| Autori | Giacomo Picchiarelli |
| Creata / aggiornata | 2026-08-17 |
| Discussione | — |
| Richiede | PNT-0001, PNT-0364, PNT-0366, PNT-0368 |
| Grado | G2 |
| Stato attuativo | Candidato completo da RIG1 validata ad AArch64/TALO e Mach-O sulla macchina Seed; entrambe le varianti eseguite, uscita 42 |

## 2. Abstract

La proposta aggiunge alla RI generale il tipo locale
`Somma[Intero,Intero]`, due iniezioni distinte e un terminale che analizza
obbligatoriamente entrambi i casi. Ogni ramo riceve il contenuto tramite un
parametro di blocco `Intero`. Il valore resta privo di identità e non introduce
sintassi sorgente, TALE-0 o ABI per varianti.

## 3. Motivazione

| Quesito | Risposta |
| --- | --- |
| Nuova classe di programmi | Trasformazioni RI che distinguono due esiti con contenuto tipato, inclusi successo ed errore |
| Proprietà del compilatore | Discriminante verificato, analisi esaustiva e trasferimento del contenuto al ramo scelto |
| Avvicinamento a `talec` in TALE | Parser e verificatori possono modellare risultati alternativi senza sentinelle ambigue |

## 4. Alternative considerate

| Alternativa | Valutazione |
| --- | --- |
| Codice intero sentinella | Confonderebbe contenuto ed errore e non proverebbe l'analisi; respinta |
| Coppia `(tag, contenuto)` | Non collega staticamente tag e obbligo dei due casi; respinta |
| Estrazione parziale per variante | Richiederebbe errore dinamico o valore di ripiego; respinta |
| Terminale con due successori tipati | Esaustivo, esplicito e compatibile con i parametri di blocco; proposta |

## 5. Specifica / soluzione

`inietta_somma` riceve un valore `Intero`, un lato immediato `0` (sinistra) o
`1` (destra), e definisce `Somma[Intero,Intero]`. `salta_somma` consuma la
somma e nomina due blocchi distinti. Entrambi devono iniziare con esattamente
un `parametro_blocco` di tipo `Intero`; soltanto il ramo selezionato prosegue,
ricevendo il contenuto.

RIG1 assegna i codici seguenti senza cambiare firma o record:

| Codice | Istruzione | Carico successivo |
| ---: | --- | --- |
| 15 | `inietta_somma` | destinazione `u16`, tipo `u8 = 4`, lato `u8`, contenuto `u16` |
| 16 | `salta_somma` | somma `u16`, blocco sinistro `u16`, blocco destro `u16` |

Il backend conserva discriminante e contenuto in due celle interne. Prima del
salto copia il contenuto nelle celle dei due parametri di destinazione, quindi
sceglie il blocco dal discriminante. La doppia copia non è osservabile: uno
solo dei due blocchi viene eseguito.

## 6. Proprietà

La somma è immutabile, locale, priva di identità e alias. La validazione prova
che il discriminante appartenga al dominio, i due rami siano distinti, entrambi
siano presenti e le loro firme accettino il contenuto. Non sono definiti
annidamento, tipi eterogenei, trasferimento su archi ordinari, parametro o
risultato di procedura, chiamata, layout pubblico o sintassi TALE.

## 7. Verifica

Il vettore `somma-binaria-ri.json` costruisce ed esegue separatamente la
variante sinistra con contenuto 20 e quella destra con contenuto 22, poi somma
i risultati e termina con 42. La RIG1 canonica misura 305 byte e il TALO 572
byte. Oracolo e prodotto Seed coincidono byte per byte; backend e collegatore
sulla macchina Seed producono il Mach-O pre-firma da 20.480 byte e l'eseguibile
firmato termina con 42. Discriminante fuori dominio, rami coincidenti e ramo
senza parametro sono rifiutati.

## 8. Rischi e interazioni

La disposizione interna riusa il profilo delle celle complementari di
PNT-0369 e lo stesso limite `2 × valori + parametri ≤ 15`. La copia verso
entrambi i successori è semplice ma non generalizza automaticamente a
contenuti composti. PNT-0364, PNT-0366, PNT-0368 e questa proposta restano
Bozze; il canone Accettato non cambia.

## 9. Evoluzione e compatibilità

L'estensione compatibile usa codici RIG1 prima liberi. Generalizzare contenuti,
somma annidata, ABI, sintassi o diagnostiche con carico tipato richiede un
profilo separato. RIM1 e TALE-0 restano invariati.

## 10. Profili

Una sola forma `Somma[Intero,Intero]`, locale alla procedura; lati immediati
zero e uno; terminale esaustivo verso due blocchi distinti con un parametro
`Intero`; al massimo sedici valori virtuali e limite composto
`2 × valori + parametri ≤ 15`.

## 11. Domande aperte

1. Forma sorgente e TALE-0 per costruzione e corrispondenza esaustiva.
2. Somme eterogenee e contenuti composti.
3. Risultati di procedura e ABI delle varianti.

## 12. Riferimenti

PNT-0001 (Accettata); PNT-0364, PNT-0366, PNT-0368, PNT-0369 e questa
proposta (Bozze); `docs/agentic/policy-evidenze.md`.
