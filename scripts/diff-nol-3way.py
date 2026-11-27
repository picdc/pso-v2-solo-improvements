#!/usr/bin/env python3
"""3-way diff on NOL dumps to isolate item counters.

T0 = fresh spawn, T1 = after 1 Monomate + 4 monsters killed, T2 = after 2nd Monomate.

Looks for bytes that decrement monotonically 10->9->8 (pure counter) across the
3 dumps, separating from "one-shot" changes (e.g. side-effects of the monsters
killed between T0 and T1).
"""

from pathlib import Path

RAM_BASE = 0x8C000000
RAM_SIZE = 0x01000000

INST_BASE = 0x8CFBB870  # NOL's slot-3 instance
INST_SIZE = 0x3000


def load(p):
    d = Path(p).read_bytes()
    assert len(d) == RAM_SIZE
    return d


t0 = load(str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram-nol-T0.bin'))
t1 = load(str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram-nol-T1.bin'))
t2 = load(str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram-nol-T2.bin'))

off0 = INST_BASE - RAM_BASE

# === u8 analysis ===
monotonic_decr = []          # T0 > T1 > T2, all deltas > 0
single_step_between_T1_T2 = []  # T0 == T1 but T2 < T1
single_step_between_T0_T1 = []  # T1 < T0 but T1 == T2
any_change = 0

for i in range(INST_SIZE):
    a, b, c = t0[off0+i], t1[off0+i], t2[off0+i]
    if a == b == c:
        continue
    any_change += 1
    if a > b > c:
        monotonic_decr.append((i, a, b, c))
    if a == b and c < b:
        single_step_between_T1_T2.append((i, a, b, c))
    if a > b and b == c:
        single_step_between_T0_T1.append((i, a, b, c))

print(f"NOL instance: {any_change} bytes changed across (T0, T1, T2)")
print()
print(f"=== u8 MONOTONIC decrement (T0 > T1 > T2) — {len(monotonic_decr)} hits ===")
print("Most promising as item counter: decrements on every use.")
for off, a, b, c in monotonic_decr[:40]:
    print(f"  +0x{off:04X} (abs 0x{INST_BASE+off:08X}) : {a} -> {b} -> {c}  (delta {a-b}, {b-c})")

print()
print(f"=== u8 single-step between T1->T2 (T0==T1, T2<T1) — {len(single_step_between_T1_T2)} hits ===")
print("Bytes that changed ONLY at 2nd Monomate use (not at 1st).")
for off, a, b, c in single_step_between_T1_T2[:20]:
    print(f"  +0x{off:04X} (abs 0x{INST_BASE+off:08X}) : {a} -> {b} -> {c}")

print()
print(f"=== u8 single-step between T0->T1 (T1<T0, T1==T2) — {len(single_step_between_T0_T1)} hits ===")
print("Bytes that changed ONLY at 1st Monomate (or at the 4 kills — contaminating signal).")
print(f"(showing only first 20)")
for off, a, b, c in single_step_between_T0_T1[:20]:
    print(f"  +0x{off:04X} (abs 0x{INST_BASE+off:08X}) : {a} -> {b} -> {c}")

# === u16 LE monotonic ===
print()
print("=== u16 LE MONOTONIC decrement ===")
u16_hits = []
for i in range(INST_SIZE - 1):
    a = int.from_bytes(t0[off0+i:off0+i+2], "little")
    b = int.from_bytes(t1[off0+i:off0+i+2], "little")
    c = int.from_bytes(t2[off0+i:off0+i+2], "little")
    if a > b > c and (a - b) < 1000 and (b - c) < 1000:
        u16_hits.append((i, a, b, c))
print(f"  {len(u16_hits)} hits")
for off, a, b, c in u16_hits[:30]:
    print(f"  +0x{off:04X} (abs 0x{INST_BASE+off:08X}) : {a} -> {b} -> {c}  (delta {a-b}, {b-c})")
