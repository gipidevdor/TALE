/* SPDX-License-Identifier: BSD-3-Clause */
#include "talo.h"
#include "../fondazione/le.h"

int tale_talo_header_scrivi(uint8_t *buf, size_t len, const tale_talo_header *h)
{
    size_t i;
    if (buf == NULL || h == NULL || len < TALE_TALO_HEADER_SIZE)
        return TALE_TALO_E_LIMITI;
    for (i = 0; i < TALE_TALO_HEADER_SIZE; i++)
        buf[i] = 0;
    buf[0] = 0x54;
    buf[1] = 0x41;
    buf[2] = 0x4C;
    buf[3] = 0x4F;
    if (tale_le_u16_scrivi(buf, len, 4, h->versione_formato) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u16_scrivi(buf, len, 6, h->architettura) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u16_scrivi(buf, len, 8, h->ordine_byte) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u16_scrivi(buf, len, 10, h->conteggio_sezioni) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u32_scrivi(buf, len, 12, h->riservato) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u64_scrivi(buf, len, 16, h->dimensione_file) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u64_scrivi(buf, len, 24, h->impronta) != 0)
        return TALE_TALO_E_LIMITI;
    return TALE_TALO_OK;
}

int tale_talo_header_leggi(const uint8_t *buf, size_t len, tale_talo_header *out)
{
    if (buf == NULL || out == NULL || len < TALE_TALO_HEADER_SIZE)
        return TALE_TALO_E_LIMITI;
    if (buf[0] != 0x54 || buf[1] != 0x41 || buf[2] != 0x4C || buf[3] != 0x4F)
        return TALE_TALO_E_MAGIA;
    if (tale_le_u16_leggi(buf, len, 4, &out->versione_formato) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u16_leggi(buf, len, 6, &out->architettura) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u16_leggi(buf, len, 8, &out->ordine_byte) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u16_leggi(buf, len, 10, &out->conteggio_sezioni) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u32_leggi(buf, len, 12, &out->riservato) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u64_leggi(buf, len, 16, &out->dimensione_file) != 0)
        return TALE_TALO_E_LIMITI;
    if (tale_le_u64_leggi(buf, len, 24, &out->impronta) != 0)
        return TALE_TALO_E_LIMITI;
    return TALE_TALO_OK;
}

int tale_talo_header_valida(const tale_talo_header *h, size_t len_file)
{
    if (h == NULL)
        return TALE_TALO_E_LIMITI;
    if (h->versione_formato != TALE_TALO_VERSIONE)
        return TALE_TALO_E_VERSIONE;
    if (h->architettura != TALE_TALO_ARCH_AARCH64)
        return TALE_TALO_E_ARCH;
    if (h->ordine_byte != TALE_TALO_LE)
        return TALE_TALO_E_ARCH;
    if (h->conteggio_sezioni < 1 || h->riservato != 0)
        return TALE_TALO_E_LIMITI;
    if (h->dimensione_file != (uint64_t)len_file)
        return TALE_TALO_E_LIMITI;
    return TALE_TALO_OK;
}
