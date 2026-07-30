# Template PNT

Copiare questo file in `proposte/PNT-NNNN-titolo-breve.md` e sostituire i campi. Non omettere sezioni obbligatorie: se non applicabili, scrivere esplicitamente «Non applicabile» con motivazione.

---

```yaml
---
pnt: NNNN
titolo: "Titolo della proposta"
stato: Bozza
tipo: Standard | Informativa | Processo
creata: AAAA-MM-GG
aggiornata: AAAA-MM-GG
autori:
  - Nome
discussione: URL o riferimento al canale di discussione
sostituisce: null
sostituita_da: null
richiede:
  - 0001
---
```

# PNT-NNNN — Titolo della proposta

## 1. Metadati

| Campo | Valore |
| --- | --- |
| Numero | PNT-NNNN |
| Titolo | … |
| Stato | Bozza |
| Tipo | Standard / Informativa / Processo |
| Autori | … |
| Creata | AAAA-MM-GG |
| Aggiornata | AAAA-MM-GG |
| Discussione | … |
| Sostituisce | — |
| Sostituita da | — |
| Richiede | PNT-0001 (di norma) |

## 2. Abstract

Sintesi in al massimo un paragrafo: problema, direzione della soluzione, impatto atteso.

## 3. Motivazione

### 3.1 Problema

Quale lacuna, ambiguità o rischio concreto affronta la proposta? Con esempi se utili.

### 3.2 Perché nel linguaggio o nella catena degli strumenti

Perché la soluzione appartiene al linguaggio TALE, al compilatore, al runtime, allo standard di libreria o al processo normativo — e non a convenzioni esterne o a un singolo progetto applicativo.

## 4. Alternative considerate

Elenco delle alternative scartate (inclusa «non fare nulla»), con criteri di confronto e motivo del rifiuto.

## 5. Specifica / soluzione

Descrizione normativa di ciò che si propone: sintassi, semantica, API, regole di processo o vincoli di implementazione. Deve essere sufficiente a implementare o a giudicare conformità.

## 6. Proprietà

### 6.1 Proprietà garantite

Cosa la proposta rende vero in modo verificabile (sicurezza di memoria, determinismo lessicale, compatibilità di profilo, ecc.).

### 6.2 Proprietà non garantite

Limiti espliciti: cosa resta fuori ambito, quali garanzie non si pretendono.

## 7. Verifica

Come si dimostra o si controlla la conformità: test, prove, checklist di revisione, casi d’angolo obbligatori.

## 8. Rischi e interazioni

Rischi di implementazione, di adozione, di regressione; interazioni con altre PNT accettate o in discussione.

## 9. Evoluzione e compatibilità

Politica di versionamento, deprecazione, migrazione; impatto su codice o documenti esistenti.

## 10. Profili

Su quali profili TALE (o sottoinsiemi del linguaggio/toolchain) la proposta è obbligatoria, opzionale o non applicabile. Se i profili non sono ancora stabilizzati in PNT-0001 o successive, dichiararlo e proporre un’ipotesi minima.

## 11. Domande aperte

Punti ancora da chiudere in discussione. Se nessuno: «Nessuna».

## 12. Riferimenti

Documenti, PNT correlate, letteratura, precedenti. Se nessuno: «Nessuno».

---

### Tipi di proposta

- **Standard** — modifica o precisa linguaggio, compilatore, runtime, libreria standard o interfacce pubbliche.
- **Informativa** — guida, razionale, catalogo; non vincola da sola l’implementazione.
- **Processo** — modifica il ciclo di vita delle PNT o la governance normativa.
