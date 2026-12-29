"""Run under `qemu-x86_64 -cpu Penryn` (SSE4.1, NO SSE4.2): import numpy
and exercise core ops. The upstream numpy >= 2.4 wheels fail exactly here
('built with baseline X86_V2 but your machine doesn't support X86_V2');
ours must pass."""
import sys

import numpy as np
from numpy._core._multiarray_umath import __cpu_baseline__, __cpu_dispatch__

a = np.arange(1_000_000, dtype=np.float64)
assert float(a.sum()) == 499999500000.0
m = np.eye(3)
assert np.allclose(m @ m, m)
l = np.linspace(0.0, 1.0, 7)
assert l[-1] == 1.0
b = np.random.default_rng(0).standard_normal((64, 64))
assert np.allclose(b @ np.linalg.inv(b), np.eye(64), atol=1e-6)

print(
    f"penryn-ok python={sys.version.split()[0]} numpy={np.__version__} "
    f"baseline={__cpu_baseline__} dispatch={len(__cpu_dispatch__)} targets"
)
