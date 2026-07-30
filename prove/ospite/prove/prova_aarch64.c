/* SPDX-License-Identifier: BSD-3-Clause */
#include <stdio.h>
#include "../aarch64/catalogo.h"

static int fallimenti;

static void verifica(int cond, const char *msg) {
    if (!cond) {
        fprintf(stderr, "FALLITO: %s\n", msg);
        fallimenti++;
    }
}

static void round_trip(TaleA64Istruzione in, uint32_t atteso, const char *nome) {
    uint32_t w = 0, w2 = 0;
    TaleA64Istruzione out;
    verifica(tale_a64_encode(&in, &w) == TALE_OK, nome);
    verifica(w == atteso, nome);
    verifica(tale_a64_decode(w, &out) == TALE_OK, nome);
    verifica(out.op == in.op, nome);
    if (in.op == TALE_A64_SVC) {
        verifica(out.imm16 == in.imm16, nome);
    } else if (in.op == TALE_A64_RET) {
        verifica(out.rd == in.rd, nome);
    } else {
        verifica(out.rd == in.rd && out.hw == in.hw && out.imm16 == in.imm16, nome);
    }
    verifica(tale_a64_encode(&out, &w2) == TALE_OK && w2 == w, nome);
}

int main(void) {
    TaleA64Istruzione m0 = { TALE_A64_MOVZ, 0, 0, 42 };
    TaleA64Istruzione m16 = { TALE_A64_MOVZ, 16, 0, 1 };
    TaleA64Istruzione svc = { TALE_A64_SVC, 0, 0, 0x80 };
    TaleA64Istruzione ret = { TALE_A64_RET, 30, 0, 0 };
    TaleA64Istruzione movk = { TALE_A64_MOVK, 0, 1, 0x1234 };

    round_trip(m0, 0xD2800540u, "movz X0,#42");
    round_trip(m16, 0xD2800030u, "movz X16,#1");
    round_trip(svc, 0xD4001001u, "svc #0x80");
    round_trip(ret, 0xD65F03C0u, "ret");
    round_trip(movk, 0xF2A24680u, "movk X0,#0x1234,lsl#16");

    {
        TaleA64Istruzione bad;
        verifica(tale_a64_decode(0xFFFFFFFFu, &bad) == TALE_ERR_FORMATO, "decode sconosciuta");
    }

    if (fallimenti) {
        fprintf(stderr, "%d fallimenti\n", fallimenti);
        return 1;
    }
    puts("prova_aarch64: OK");
    return 0;
}
