/* SPDX-License-Identifier: BSD-3-Clause */
#include <stdio.h>
#include <string.h>
#include "../talo/talo.h"
#include "../macho/macho.h"

static int fallimenti;

static void verifica(int cond, const char *msg) {
    if (!cond) {
        fprintf(stderr, "FALLITO: %s\n", msg);
        fallimenti++;
    }
}

int main(void) {
    uint8_t buf[64];
    size_t off = 0;
    TaleTaloIntestazione h = {
        .magia = TALE_TALO_MAGIA,
        .versione_formato = TALE_TALO_VERSIONE,
        .architettura = TALE_TALO_ARCH_AARCH64,
        .ordine_byte = TALE_TALO_LE,
        .conteggio_sezioni = 1,
        .riservato = 0,
        .dimensione_file = 32,
        .impronta = 0
    };
    TaleTaloIntestazione letta;
    size_t scritti = 0;

    memset(buf, 0, sizeof buf);
    verifica(tale_talo_scrivi_intestazione(buf, sizeof buf, &off, &h) == TALE_OK, "scrivi header");
    verifica(off == 32, "header 32 byte");
    verifica(buf[0] == 'T' && buf[1] == 'A' && buf[2] == 'L' && buf[3] == 'O', "magia ASCII");

    off = 0;
    verifica(tale_talo_leggi_intestazione(buf, 32, &off, &letta) == TALE_OK, "leggi header");
    verifica(tale_talo_valida_intestazione(&letta) == TALE_OK, "valida ok");
    verifica(letta.conteggio_sezioni == 1 && letta.dimensione_file == 32, "campi");

    letta.magia = 0;
    verifica(tale_talo_valida_intestazione(&letta) == TALE_ERR_FORMATO, "magia cattiva");
    letta.magia = TALE_TALO_MAGIA;
    letta.versione_formato = 99;
    verifica(tale_talo_valida_intestazione(&letta) == TALE_ERR_VERSIONE, "versione cattiva");

    verifica(tale_macho_scrivi_eseguibile_minimo(buf, sizeof buf, &scritti, NULL, 0)
                 == TALE_ERR_NON_IMPLEMENTATO,
             "macho stub");

    if (fallimenti) {
        fprintf(stderr, "%d fallimenti\n", fallimenti);
        return 1;
    }
    puts("prova_talo: OK");
    return 0;
}
