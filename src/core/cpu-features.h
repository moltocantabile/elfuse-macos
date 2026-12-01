#pragma once

#include <stdbool.h>
#include <Hypervisor/Hypervisor.h>

/* Shared policy for the MRS and auxiliary-vector views of FEAT_AFP.
 * Bootstrap also verifies that the created vCPU exposes the hardware field.
 */
bool guest_cpu_has_afp(void);

bool guest_cpu_requires_tso(void);
bool guest_cpu_tso_enabled(hv_vcpu_t vcpu);
bool guest_cpu_set_tso(hv_vcpu_t vcpu, bool enabled);
