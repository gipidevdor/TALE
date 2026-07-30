/* SPDX-License-Identifier: BSD-3-Clause */
#include <stdio.h>
#include <string.h>
#include "../fondazione/binario.h"

static int fallimenti;

static void verifica(int cond, const char *msg) {
    if (!cond) {
        fprintf(stderr, "FALLITO: %s\n", msg);
        fallimenti++;
    }
}

int main(void) {
    uint8_t buf[32];
    size_t off = 0;
    uint16_t u16;
    uint32_t u32;
    uint64_t u64;
    uint8_t u8;

    memset(buf, 0, sizeof buf);
    verifica(tale_scrivi_u16_le(buf, sizeof buf, &off, 0xBEEFu) == TALE_OK, "scrivi u16");
    verifica(tale_scrivi_u32_le(buf, sizeof buf, &off, 0xDEADBEEFul) == TALE_OK, "scrivi u32");
    verifica(tale_scrivi_u64_le(buf, sizeof buf, &off, 0x0123456789ABCDEFull) == TALE_OK, "scrivi u64");
    verifica(off == 14, "offset dopo scritture");

    off = 0;
    verifica(tale_leggi_u16_le(buf, 14, &off, &u16) == TALE_OK && u16 == 0xBEEFu, "leggi u16");
    verifica(tale_leggi_u32_le(buf, 14, &off, &u32) == TALE_OK && u32 == 0xDEADBEEFul, "leggi u32");
    verifica(tale_leggi_u64_le(buf, 14, &off, &u64) == TALE_OK && u64 == 0x0123456789ABCDEFull, "leggi u64");

    off = 0;
    verifica(tale_scrivi_u8(buf, 1, &off, 1) == TALE_OK, "scrivi u8 ok");
    verifica(tale_scrivi_u8(buf, 1, &off, 2) == TALE_ERR_OVERFLOW, "overflow scrittura");
    off = 0;
    verifica(tale_leggi_u8(buf, 0, &off, &u8) == TALE_ERR_OVERFLOW, "overflow lettura");

    if (fallimenti) {
        fprintf(stderr, "%d fallimenti\n", fallimenti);
        return 1;
    }
    puts("prova_fondazione: OK");
    return 0;
}
