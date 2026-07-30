#ifndef TALE_AARCH64_CODIFICA_H
#define TALE_AARCH64_CODIFICA_H

#include <stdint.h>
#include <stdbool.h>

/* PNT-0003 — sottoinsieme minimo. */

typedef enum {
    TALE_A64_SCONOSCIUTA = 0,
    TALE_A64_MOVZ64,
    TALE_A64_MOVK64,
    TALE_A64_SVC,
    TALE_A64_RET
} tale_a64_forma;

typedef struct {
    tale_a64_forma forma;
    uint8_t rd;      /* 0..31 per MOV*; Xn per RET */
    uint8_t hw;      /* 0..3 → shift 0,16,32,48 */
    uint16_t imm16;
} tale_a64_istr;

bool tale_a64_codifica(const tale_a64_istr *in, uint32_t *word_out);
bool tale_a64_decodifica(uint32_t word, tale_a64_istr *out);

/* Programma campione exit 42 (3 word). */
bool tale_a64_programma_exit42(uint32_t out[3]);

#endif
