/* SPDX-License-Identifier: BSD-3-Clause */
#ifndef TALE_AARCH64_ENCODE_H
#define TALE_AARCH64_ENCODE_H

#include <stdint.h>

enum {
    TALE_A64_OK = 0,
    TALE_A64_ERR_CAMPO = -1,
    TALE_A64_ERR_FORMA = -2
};

typedef enum {
    TALE_A64_MOVZ = 1,
    TALE_A64_MOVK = 2,
    TALE_A64_SVC = 3,
    TALE_A64_RET = 4
} tale_a64_forma;

typedef struct {
    tale_a64_forma forma;
    uint8_t rd;
    uint8_t hw;
    uint16_t imm16;
} tale_a64_istr;

int tale_a64_encode(const tale_a64_istr *istr, uint32_t *word);
int tale_a64_decode(uint32_t word, tale_a64_istr *istr);

#endif
