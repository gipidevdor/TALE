/* SPDX-License-Identifier: BSD-3-Clause */
#include "catalogo.h"

TaleEsito tale_a64_decode(uint32_t word, TaleA64Istruzione *out) {
    if (!out) return TALE_ERR_ARGOMENTO;
    out->op = TALE_A64_SCONOSCIUTA;
    out->rd = 0;
    out->hw = 0;
    out->imm16 = 0;

    if ((word & TALE_A64_MASK_MOVZ) == TALE_A64_MOVZ_BASE) {
        out->op = TALE_A64_MOVZ;
        out->hw = (uint8_t)((word >> 21) & 0x3u);
        out->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        out->rd = (uint8_t)(word & 0x1Fu);
        if (out->rd > 30) return TALE_ERR_FORMATO;
        return TALE_OK;
    }
    if ((word & TALE_A64_MASK_MOVK) == TALE_A64_MOVK_BASE) {
        out->op = TALE_A64_MOVK;
        out->hw = (uint8_t)((word >> 21) & 0x3u);
        out->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        out->rd = (uint8_t)(word & 0x1Fu);
        if (out->rd > 30) return TALE_ERR_FORMATO;
        return TALE_OK;
    }
    if ((word & TALE_A64_MASK_SVC) == TALE_A64_SVC_BASE) {
        out->op = TALE_A64_SVC;
        out->imm16 = (uint16_t)((word >> 5) & 0xFFFFu);
        return TALE_OK;
    }
    if ((word & TALE_A64_MASK_RET) == TALE_A64_RET_BASE) {
        out->op = TALE_A64_RET;
        out->rd = (uint8_t)((word >> 5) & 0x1Fu);
        if (out->rd > 30) return TALE_ERR_FORMATO;
        return TALE_OK;
    }
    return TALE_ERR_FORMATO;
}
