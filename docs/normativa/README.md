# Normativa TALE

Questa cartella contiene le **Proposte Normative TALE (PNT)**, cioè il sistema
con cui il progetto formula, discute e adotta decisioni su linguaggio, formati,
catena degli strumenti e governo del progetto.

La normativa non coincide con la documentazione in generale. Una guida può
spiegare una decisione; una specifica tecnica può descriverne l’attuazione; una
prova può mostrarne gli effetti. Soltanto una PNT Accettata, nel proprio ambito,
trasforma la decisione in canone.

## Da dove iniziare

| Risorsa | Funzione |
| --- | --- |
| [`PANORAMICA.md`](PANORAMICA.md) | Vista tematica e percorso di lettura umano |
| [`INDICE.md`](INDICE.md) | Registro ufficiale di numeri, titoli, stati e percorsi |
| [`proposte/PNT-0000-processo.md`](proposte/PNT-0000-processo.md) | Ciclo di vita e regole delle PNT |
| [`proposte/PNT-0001-documento-fondativo.md`](proposte/PNT-0001-documento-fondativo.md) | Identità e principi fondativi di TALE |
| [`template.md`](template.md) | Struttura obbligatoria per una nuova proposta |
| [`vettori/LEGGIMI.md`](vettori/LEGGIMI.md) | Vettori di conformità positivi e negativi |

L’`INDICE` è la fonte di verità per lo stato. Una proposta in stato **Bozza** o
**In discussione** non vincola il progetto, anche se contiene codice, vettori o
una soluzione tecnicamente convincente.

## Famiglie principali

La sequenza numerica è storica; non è una tassonomia. Per comprendere il
progetto è più utile raggruppare le PNT per responsabilità:

| Famiglia | PNT di ingresso | Contenuto |
| --- | --- | --- |
| Governo | 0000, 0015 | processo, stati, controlli e tracciabilità |
| Fondamenti | 0001 | identità del linguaggio e architettura generale |
| Formati minimi | 0002–0004 | TALO, AArch64 e Mach-O del primo traguardo |
| Catena di avvio | 0005–0010, 0012 | strumenti in TALE, TALE-Seed, seedbc, grammatica e abbassamento |
| Evoluzione futura | 0011, 0014 | concorrenza e ottimizzazione; verificare lo stato prima dell’uso |
| Primo compilatore | 0013, 0016–0315 | perimetro `talec` e crescita storica del profilo F |
| Consolidamento | 0316–0317 | 0316 e 0317 Accettate (#346); profilo consolidato F |
| Nucleo di controllo | 0318–0328 | 0318–0322 Accettate (#347); 0323–0325 Accettate (#348); 0326–0328 Accettate (#349); profilo `talec-funzioni*` |
| Nucleo moduli | 0329–0332 | 0329–0332 Accettate (#350); collegamento/moduli/TALI minimi |
| Moduli avanzati | 0333–0349 | 0333–0349 Accettate (#351–#354); TALP, grafo derivato dai metadati e piano topologico fino a cinque oggetti |
| Rappresentazione intermedia minima | 0350–0358 | 0350–0358 Accettate (#355); RIM1, sequenze e viste byte, ingresso esterno e diagnostica TRD1 |
| Nucleo semantico e RI generale | 0359–0411 | **Bozze**; TALE-0 semantica (T0Z1), RI generale (RIG1), prodotti, somme, risultati e osservazioni di fase |
| Comando unificato | 0412–0479 | **Bozze**; un solo comando da uno a quattro file `.tale` fino al Mach-O, con moduli e parte anteriore composta |

La [panoramica](PANORAMICA.md) spiega queste famiglie senza ripetere il corpo
delle proposte.

## Scrivere una nuova PNT

1. Verificare nell’[`INDICE`](INDICE.md) il prossimo numero libero e l’assenza
   di proposte sovrapposte.
2. Copiare [`template.md`](template.md) in `proposte/PNT-NNNN-titolo.md`.
3. Compilare i metadati iniziali (*frontmatter*) e tutte le sezioni obbligatorie.
4. Impostare normalmente lo stato iniziale a **Bozza**.
5. Aggiungere la riga corrispondente all’indice nella stessa modifica.
6. Eseguire `make docs-check`.

La proposta deve contenere una decisione concettuale riconoscibile. I singoli
casi di una matrice parametrica appartengono di regola ai vettori e alle prove,
non a una successione illimitata di documenti quasi identici. Questa regola di
granularità è adottata da [PNT-0316](proposte/PNT-0316-granularita-consolidamento-pnt.md)
(**Accettata**, [#346](https://github.com/gpicchiarelli/TALE/issues/346)).
[PNT-0317](proposte/PNT-0317-profilo-aritmetico-talec-consolidato.md) è
**Accettata** e sostituisce PNT-0315 come testa vigente del profilo
aritmetico; la serie F3 storica resta agli atti.

## Modificare una PNT esistente

Le correzioni editoriali che non cambiano significato possono aggiornare un
documento Accettato con particolare cautela. Un cambiamento di sintassi,
semantica, formato, profilo o processo richiede invece una nuova PNT. Una PNT
Accettata non viene riscritta retroattivamente per farle dire ciò che il
progetto ha deciso in seguito.

Una sostituzione diventa effettiva soltanto quando la nuova proposta viene
Accettata e i metadati delle proposte coinvolte vengono aggiornati secondo
PNT-0000. La presenza di una bozza di consolidamento non rende storiche le PNT
vigenti prima di tale passaggio.

## Controlli

```bash
make talenorma
make docs-check
```

`talenorma` controlla meccanicamente metadati iniziali, indice, riferimenti e sezioni
obbligatorie. Non accetta né respinge proposte e non sostituisce la decisione
dei maintainer.
