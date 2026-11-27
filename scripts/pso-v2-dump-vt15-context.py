#!/usr/bin/env python3
"""Dump SH-4 assembly context around the 56 vtable-slot-15 dispatch sites.

We want to identify which call is the enemy-death EXP award. Signals:
- Preceded by reads of the player_array (0x8C02BAB8 or 0x8C42D92C literal).
- Loops over slots 0..3 (shlr by r0 + tst bit).
- r5 loaded from an enemy field (likely the base_exp lookup result).
"""

from pathlib import Path
import struct

BIN = str(Path(__file__).resolve().parent.parent / 'dumps' / 'pso-ram.bin')
BASE = 0x8C000000

SITES = [
    0x8C019A7A, 0x8C01B27C, 0x8C01B362, 0x8C02BC80, 0x8C02BD9E,
    0x8C08BF66, 0x8C08E53E, 0x8C0A1C92, 0x8C0A1CCE, 0x8C0A41F2,
    0x8C0A6A72, 0x8C0A6C86, 0x8C0A6CF8, 0x8C0A6FD2, 0x8C0C49EE,
    0x8C0EEB34, 0x8C0FF02E, 0x8C0FF064, 0x8C108C82, 0x8C10A22E,
    0x8C13FD30, 0x8C1592FA, 0x8C1687AE, 0x8C1717D8, 0x8C172988,
    0x8C1877AC, 0x8C1877DC, 0x8C188D72, 0x8C190E5C, 0x8C1911FA,
    0x8C1989F0, 0x8C19F04E, 0x8C19F17A, 0x8C1A4354, 0x8C1AAB7E,
    0x8C1D1894, 0x8C1D2974, 0x8C1D3578, 0x8C2170D4, 0x8C21DEB2,
]


def u16(data, off):
    return struct.unpack_from('<H', data, off)[0]


def u32(data, off):
    return struct.unpack_from('<I', data, off)[0]


def disasm_one(data, va):
    """Very partial SH-4 disassembler — enough to identify common ops."""
    off = va - BASE
    if off < 0 or off + 2 > len(data):
        return '???'
    inst = u16(data, off)
    n = (inst >> 8) & 0xF
    m = (inst >> 4) & 0xF
    d = inst & 0xFF
    d4 = inst & 0xF

    if (inst & 0xF00F) == 0x500F:
        return f'mov.l @(0x3C, r{m}), r{n}'
    if (inst & 0xF00F) == 0x5000:
        return f'mov.l @({d4*4:#x}, r{m}), r{n}'
    if (inst & 0xF00F) == 0x6003:
        return f'mov r{m}, r{n}'
    if (inst & 0xF00F) == 0x6000:
        return f'mov.l @r{m}, r{n}'
    if (inst & 0xF00F) == 0x6002:
        return f'mov.l @r{m}+, r{n}'
    if (inst & 0xF00F) == 0x6001:
        return f'mov.w @r{m}, r{n}'
    if (inst & 0xF00F) == 0x400B:
        return f'jsr @r{n}'
    if (inst & 0xF00F) == 0x400E:
        return f'ldc r{n}, sr'
    if inst == 0x0009:
        return 'nop'
    if (inst & 0xFF00) == 0xD000:
        # mov.l @(disp, pc), r_n  (disp scaled by 4)
        target = ((va + 4) & ~3) + d * 4
        lit_off = target - BASE
        lit = u32(data, lit_off) if 0 <= lit_off < len(data) - 4 else None
        n = (inst >> 8) & 0xF
        if lit is not None:
            return f'mov.l @(pc+0x{d*4:X})={lit:#010x}, r{n}'
        return f'mov.l @(pc+0x{d*4:X}), r{n}'
    if (inst & 0xFF00) == 0x9000:
        target = va + 4 + d * 2
        lit_off = target - BASE
        lit = u16(data, lit_off) if 0 <= lit_off < len(data) - 2 else None
        if lit is not None:
            return f'mov.w @(pc+0x{d*2:X})={lit:#06x}, r{n}'
        return f'mov.w @(pc+0x{d*2:X}), r{n}'
    if (inst & 0xFF00) == 0xE000:
        val = d if d < 128 else d - 256
        return f'mov #{val}, r{n}'
    if (inst & 0xF00F) == 0x300C:
        return f'add r{m}, r{n}'
    if (inst & 0xF00F) == 0x3008:
        return f'sub r{m}, r{n}'
    if (inst & 0xF00F) == 0x2008:
        return f'tst r{m}, r{n}'
    if (inst & 0xF00F) == 0x200A:
        return f'xor r{m}, r{n}'
    if (inst & 0xF00F) == 0x200B:
        return f'or r{m}, r{n}'
    if (inst & 0xF00F) == 0x2009:
        return f'and r{m}, r{n}'
    if (inst & 0xFF00) == 0x8900:
        target = va + 4 + (d if d < 128 else d - 256) * 2
        return f'bt 0x{target:08X}'
    if (inst & 0xFF00) == 0x8B00:
        target = va + 4 + (d if d < 128 else d - 256) * 2
        return f'bf 0x{target:08X}'
    if (inst & 0xFF00) == 0x8F00:
        target = va + 4 + (d if d < 128 else d - 256) * 2
        return f'bf/s 0x{target:08X}'
    if (inst & 0xFF00) == 0x8D00:
        target = va + 4 + (d if d < 128 else d - 256) * 2
        return f'bt/s 0x{target:08X}'
    if (inst & 0xF000) == 0xA000:
        disp = inst & 0xFFF
        if disp & 0x800:
            disp -= 0x1000
        target = va + 4 + disp * 2
        return f'bra 0x{target:08X}'
    if (inst & 0xF000) == 0xB000:
        disp = inst & 0xFFF
        if disp & 0x800:
            disp -= 0x1000
        target = va + 4 + disp * 2
        return f'bsr 0x{target:08X}'
    if (inst & 0xF0FF) == 0x4018:
        return f'shll8 r{n}'
    if (inst & 0xF0FF) == 0x4019:
        return f'shlr8 r{n}'
    if (inst & 0xF0FF) == 0x4008:
        return f'shll2 r{n}'
    if (inst & 0xF0FF) == 0x4009:
        return f'shlr2 r{n}'
    if (inst & 0xF0FF) == 0x4000:
        return f'shll r{n}'
    if (inst & 0xF0FF) == 0x4001:
        return f'shlr r{n}'
    if (inst & 0xF0FF) == 0x4004:
        return f'rotl r{n}'
    if (inst & 0xF0FF) == 0x4005:
        return f'rotr r{n}'
    if (inst & 0xF00F) == 0x400D:
        return f'shld r{m}, r{n}'
    if (inst & 0xF00F) == 0x400C:
        return f'shad r{m}, r{n}'
    return f'.word 0x{inst:04X}'


def main():
    with open(BIN, 'rb') as f:
        data = f.read()

    for site in SITES:
        print(f'\n=== 0x{site:08X} ===')
        # Dump 80 bytes before, 40 bytes after
        for delta in range(-80, 42, 2):
            va = site + delta
            mark = ' <--' if delta == 0 else ''
            print(f'  0x{va:08X}: {disasm_one(data, va)}{mark}')


if __name__ == '__main__':
    main()
