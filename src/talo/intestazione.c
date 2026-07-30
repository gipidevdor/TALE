#include "intestazione.h"
#include "../fondazione/binario.h"

bool tale_talo_legge_intestazione(const uint8_t *buf, size_t len, tale_talo_intestazione *out)
{
    uint32_t riservato;
    if (buf == NULL || out == NULL)
        return false;
    if (len < TALE_TALO_INTESTAZIONE_SIZE)
        return false;
    if (buf[0] != TALE_TALO_MAGIA_0 || buf[1] != TALE_TALO_MAGIA_1
        || buf[2] != TALE_TALO_MAGIA_2 || buf[3] != TALE_TALO_MAGIA_3)
        return false;
    if (!tale_legge_u16_le(buf, len, 4, &out->versione_formato))
        return false;
    if (!tale_legge_u16_le(buf, len, 6, &out->architettura))
        return false;
    if (!tale_legge_u16_le(buf, len, 8, &out->ordine_byte))
        return false;
    if (!tale_legge_u16_le(buf, len, 10, &out->conteggio_sezioni))
        return false;
    if (!tale_legge_u32_le(buf, len, 12, &riservato))
        return false;
    if (riservato != 0)
        return false;
    if (!tale_legge_u64_le(buf, len, 16, &out->dimensione_file))
        return false;
    if (!tale_legge_u64_le(buf, len, 24, &out->impronta))
        return false;

    if (out->versione_formato != TALE_TALO_VERSIONE_FORMATO)
        return false;
    if (out->architettura != TALE_TALO_ARCH_AARCH64)
        return false;
    if (out->ordine_byte != TALE_TALO_LE)
        return false;
    if (out->conteggio_sezioni < 1)
        return false;
    if (out->dimensione_file != (uint64_t)len)
        return false;
    return true;
}

bool tale_talo_scrive_intestazione(uint8_t *buf, size_t len, const tale_talo_intestazione *in)
{
    size_t i;
    if (buf == NULL || in == NULL)
        return false;
    if (len < TALE_TALO_INTESTAZIONE_SIZE)
        return false;
    for (i = 0; i < TALE_TALO_INTESTAZIONE_SIZE; i++)
        buf[i] = 0;
    buf[0] = TALE_TALO_MAGIA_0;
    buf[1] = TALE_TALO_MAGIA_1;
    buf[2] = TALE_TALO_MAGIA_2;
    buf[3] = TALE_TALO_MAGIA_3;
    if (!tale_scrive_u16_le(buf, len, 4, in->versione_formato))
        return false;
    if (!tale_scrive_u16_le(buf, len, 6, in->architettura))
        return false;
    if (!tale_scrive_u16_le(buf, len, 8, in->ordine_byte))
        return false;
    if (!tale_scrive_u16_le(buf, len, 10, in->conteggio_sezioni))
        return false;
    if (!tale_scrive_u32_le(buf, len, 12, 0))
        return false;
    if (!tale_scrive_u64_le(buf, len, 16, in->dimensione_file))
        return false;
    if (!tale_scrive_u64_le(buf, len, 24, in->impronta))
        return false;
    return true;
}
