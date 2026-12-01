#include <pthread.h>
#include <stdlib.h>
#include <string.h>
#include <sys/sysctl.h>

#include "core/cpu-features.h"
#include "debug/log.h"

/* macOS 15 added this enum. Older SDKs need its stable system-register encoding. */
#if __MAC_OS_X_VERSION_MAX_ALLOWED < 150000
#define HV_SYS_REG_ACTLR_EL1 ((hv_sys_reg_t) 0xc081)
#endif
#define ACTLR_ENTSO (1ULL << 1)

static pthread_once_t afp_once = PTHREAD_ONCE_INIT;
static bool afp_available;

static void discover_afp(void)
{
    int supported = 0;
    size_t size = sizeof(supported);
    afp_available = sysctlbyname("hw.optional.arm.FEAT_AFP", &supported,
                                &size, NULL, 0) == 0 &&
                    size == sizeof(supported) && supported == 1;
}

bool guest_cpu_has_afp(void)
{
    pthread_once(&afp_once, discover_afp);
    return afp_available;
}

bool guest_cpu_requires_tso(void)
{
    const char *required = getenv("ELFUSE_REQUIRE_TSO");
    return required && strcmp(required, "1") == 0;
}

bool guest_cpu_tso_enabled(hv_vcpu_t vcpu)
{
    uint64_t actlr;
    return hv_vcpu_get_sys_reg(vcpu, HV_SYS_REG_ACTLR_EL1, &actlr) == HV_SUCCESS &&
           (actlr & ACTLR_ENTSO) != 0;
}

bool guest_cpu_set_tso(hv_vcpu_t vcpu, bool enabled)
{
#ifdef ELFUSE_DIAG_TSO
    const char *disabled = getenv("ELFUSE_DIAG_TSO_DISABLE");
    if (disabled && strcmp(disabled, "1") == 0)
        return false;
#endif
    uint64_t actlr;
    if (hv_vcpu_get_sys_reg(vcpu, HV_SYS_REG_ACTLR_EL1, &actlr) != HV_SUCCESS)
        return false;
    uint64_t next = enabled ? actlr | ACTLR_ENTSO : actlr & ~ACTLR_ENTSO;
    if (next != actlr &&
        (hv_vcpu_set_sys_reg(vcpu, HV_SYS_REG_ACTLR_EL1, next) != HV_SUCCESS ||
         hv_vcpu_get_sys_reg(vcpu, HV_SYS_REG_ACTLR_EL1, &actlr) != HV_SUCCESS))
        return false;
    if (((actlr & ACTLR_ENTSO) != 0) != enabled)
        return false;
    log_debug("memory model: vCPU=%llu ACTLR=0x%llx verified",
              (unsigned long long) vcpu, (unsigned long long) actlr);
    return true;
}
