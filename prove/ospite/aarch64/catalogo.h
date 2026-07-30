/* SPDX-License-Identifier: BSD-3-Clause */
#ifndef TALE_AARCH64_CATALOGO_H
#define TALE_AARCH64_CATALOGO_H

#include <stdint.h>
#include "../fondazione/binario.h"

#define TALE_A64_MOVZ_BASE  0xD2800000u
#define TALE_A64_MOVK_BASE  0xF2800000u
#define TALE_A64_SVC_BASE   0xD4000001u
#define TALE_A64_RET_BASE   0xD65F0000u

#define TALE_A64_MASK_MOVZ  0xFF800000u
#define TALE_A64_MASK_MOVK  0xFF800000u
#define TALE_A64_MASK_SVC   0xFFE0001Fu
#define TALE_A64_MASK_RET   0xFFFFFC1Fu

typedef enum {
    TALE_A64_SCONOSCIUTA = 0,
    TALE_A64_MOVZ,
    TALE_A64_MOVK,
    TALE_A64_SVC,
    TALE_A64_RET
} TaleA64Opcode;

typedef struct {
    TaleA64Opcode op;
    uint8_t rd;      /* registro destinazione / Xn per RET */
    uint8_t hw;      /* 0..3 per MOVZ/MOVK */
    uint16_t imm16;
} TaleA64Istruzione;

TaleEsito tale_a64_encode(const TaleA64Istruzione *in, uint32_t *word);
TaleEsito tale_a64_decode(uint32_t word, TaleA64Istruzione *out);

#endif
