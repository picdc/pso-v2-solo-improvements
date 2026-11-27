#!/usr/bin/env python3
"""Inspect the candidate dispatch tables more carefully.

Several candidates at 0x8C26Cxxx share entry[0x0A] = 0x8C01345C.
These could be multiple parallel dispatch tables (one per subcommand
category). Let's print all 256 (or available) entries for the most
promising candidate and look for duplicates / patterns indicating
real handlers.
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000

with open(BIN, 'rb') as f:
    data = f.read()


def read_u32(va):
    off = va - BASE
    return struct.unpack_from('<I', data, off)[0]


def inspect(table_va, count=128):
    print(f'\n=== Table at 0x{table_va:08X} ===')
    for i in range(count):
        v = read_u32(table_va + i * 4)
        in_code = 0x8C010000 <= v <= 0x8C800000
        marker = '' if in_code else '  ← out-of-range'
        if i < 0x10 or v == 0x8C01345C or i == 0x0A or i == 0x81 or i == 0x82:
            print(f'  [0x{i:02X}] = 0x{v:08X}{marker}')


# Candidates from prior scan
CANDIDATES = [
    0x8C26C504, 0x8C26C844, 0x8C26CB00, 0x8C26CC94, 0x8C26CF18,
    0x8C26D244, 0x8C26D400, 0x8C26D56C, 0x8C26D77C, 0x8C26D944,
    0x8C26DB24, 0x8C26DCE4, 0x8C26DEA0, 0x8C26E128, 0x8C26E2F0,
]

for c in CANDIDATES[:5]:
    inspect(c, count=0x85)

# Inspect what's at 0x8C01345C — the candidate 6x0A handler
print('\n\n=== Function at 0x8C01345C (candidate 6x0A handler) ===')
off_fn = 0x01345C
for i in range(0, 64, 2):
    b = data[off_fn + i:off_fn + i + 2]
    print(f'  0x{0x8C000000 + off_fn + i:08X}: {b.hex()}')
