# Analisi qualitativa dell'Onda F

Stato rilevato il 2026-08-01. Questa vista è informativa: numeri e stati
ufficiali restano in [`INDICE.md`](../normativa/INDICE.md).

## Esito

L'ultimo incremento completato è PNT-0315/F3km: `talec.seed` accetta fino a
tre binding e 74 operandi e attraversa la catena fino a Mach-O. La baseline
locale ha verificato 299 canoni, 841 negativi, gli artefatti seedbc e la catena
host. Non sono stati rilevati fallimenti preesistenti.

## Classificazione

| Intervallo | Natura prevalente | Proprietà introdotta |
| --- | --- | --- |
| PNT-0016 | Qualitativa | primo periodo TALE compilabile |
| PNT-0017–0231 circa | Mista | binding, nomi, tre operatori e crescita iniziale delle espressioni |
| Famiglia successiva fino a PNT-0315 | Quantitativa | combinazioni di 1…3 binding e soglie adiacenti fino a 74 operandi |
| PNT-0316/0317 | Consolidamento proposto | Bozze; non sono canone e non sostituiscono la famiglia |
| PNT-0318 | Qualitativa proposta | procedure, parametri, chiamata e ritorno tipati |

La parte quantitativa non è inutile: ha esercitato il ciclo consolidato, il
limite seedbc e il corpus diagnostico. Dopo la generalizzazione interna del
parser, però, le soglie adiacenti non rappresentano più decisioni linguistiche
distinte. I limiti artificiali correnti sono tre binding e 74 operandi; restano
normativi finché le Bozze di consolidamento non completano il processo.

## Duplicazioni e consolidamento

Le PNT della matrice lunghezza × numero di binding × posizione del nome sono
casi applicativi di invarianti comuni: ambiente ordinato, risoluzione locale,
valutazione sinistra-associativa e intervallo 0…255. Non vanno riscritte
retroattivamente. PNT-0316 propone la regola di granularità e PNT-0317 il
contratto parametrico; finché restano Bozze, PNT-0016–0315 conservano autorità.

## Nuova direzione

La pianificazione usa due assi indipendenti:

| Asse | Tratto corrente | Prossimo avanzamento |
| --- | --- | --- |
| Verticale | sorgente → TALE-0 tipizzata → AArch64 → TALO → Mach-O, candidato PNT-0318 attraversato | consolidare prove e avanzare senza saltare stadi |
| Orizzontale | letterali → nomi → espressioni → procedure candidate | variabili → selezione → iterazione → tipi composti → memoria |

Ogni onda successiva deve dichiarare: proprietà qualitativa; tratto verticale;
capacità orizzontale; nuovo programma compilabile; nuovo errore diagnosticato;
evidenza riproducibile. Una soglia numerica merita norma separata soltanto se
attraversa una codifica, rimuove un limite architetturale o dimostra una
proprietà prima non verificata.
