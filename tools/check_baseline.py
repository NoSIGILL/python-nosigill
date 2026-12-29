"""Assert the installed numpy wheel carries NO mandatory SIMD baseline.

NoSIGILL guarantee: every wheel here is built with -Dcpu-baseline=NONE, so
numpy's own import-time CPU check passes on any plain x86-64 (SSE2) CPU.
This script makes the guarantee explicit in CI: the runtime-reported
baseline must be empty and basic ops must produce correct results.
"""
import sys

import numpy as np
from numpy._core._multiarray_umath import __cpu_baseline__, __cpu_dispatch__

print("numpy", np.__version__, "python", sys.version.split()[0])
print("baseline:", __cpu_baseline__)
print("dispatch:", __cpu_dispatch__)

if __cpu_baseline__:
    raise SystemExit(f"FAIL: baseline is not empty: {__cpu_baseline__}")

a = np.arange(1_000_000, dtype=np.float64)
assert float(a.sum()) == 499999500000.0, a.sum()
m = np.eye(3)
assert np.allclose(m @ m, m)
l = np.linspace(0.0, 1.0, 7)
assert l[-1] == 1.0 and l[3] == 0.5
b = a.astype(np.float32)
assert np.isclose(float((b * 2.0).mean()), float((a * 2.0).mean()))

print("OK: empty baseline, ops correct")
