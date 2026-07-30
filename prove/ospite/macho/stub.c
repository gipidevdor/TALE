#include "stub.h"

bool tale_macho_intestazione_minima(tale_macho_minimo *out)
{
    if (out == NULL)
        return false;
    out->magic = TALE_MH_MAGIC_64;
    out->cputype = TALE_CPU_TYPE_ARM64;
    out->filetype = TALE_MH_EXECUTE;
    return true;
}
