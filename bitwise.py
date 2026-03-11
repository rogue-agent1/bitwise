#!/usr/bin/env python3
"""bitwise - Binary/hex/decimal converter and bitwise operations.

Single-file, zero-dependency CLI.
"""

import sys
import argparse


def parse_num(s):
    """Parse number from various formats."""
    s = s.strip()
    if s.startswith("0b"):
        return int(s, 2)
    if s.startswith("0o"):
        return int(s, 8)
    if s.startswith("0x"):
        return int(s, 16)
    return int(s)


def fmt_num(n, bits=None):
    """Format number in all bases."""
    if bits is None:
        bits = max(8, (n.bit_length() + 7) // 8 * 8) if n >= 0 else 32
    mask = (1 << bits) - 1
    unsigned = n & mask
    bin_str = format(unsigned, f"0{bits}b")
    # Group by 8
    grouped = " ".join(bin_str[i:i+8] for i in range(0, len(bin_str), 8))
    return {
        "decimal": n,
        "hex": f"0x{unsigned:0{bits//4}x}",
        "octal": f"0o{unsigned:o}",
        "binary": f"0b{grouped}",
        "unsigned": unsigned,
        "bits": bits,
    }


def cmd_convert(args):
    """Convert between bases."""
    n = parse_num(args.number)
    info = fmt_num(n, args.bits)
    print(f"  Decimal:  {info['decimal']}")
    print(f"  Hex:      {info['hex']}")
    print(f"  Octal:    {info['octal']}")
    print(f"  Binary:   {info['binary']}")
    print(f"  Unsigned: {info['unsigned']} ({info['bits']}-bit)")


def cmd_op(args):
    """Bitwise operation between two numbers."""
    a, b = parse_num(args.a), parse_num(args.b)
    ops = {
        "and": a & b, "or": a | b, "xor": a ^ b,
        "nand": ~(a & b), "nor": ~(a | b),
        "shl": a << b, "shr": a >> b,
    }
    op = args.op.lower()
    if op not in ops:
        print(f"Unknown op: {op}. Use: {', '.join(ops)}")
        return 1
    result = ops[op]
    bits = args.bits or max(8, max(a.bit_length(), b.bit_length(), result.bit_length()) + 1)
    bits = ((bits + 7) // 8) * 8
    mask = (1 << bits) - 1
    print(f"  A:      {format(a & mask, f'0{bits}b')}")
    print(f"  B:      {format(b & mask, f'0{bits}b')}")
    print(f"  {op.upper():6s}  {format(result & mask, f'0{bits}b')}")
    print(f"  = {result} (0x{result & mask:x})")


def cmd_mask(args):
    """Generate bitmask."""
    width = args.width
    offset = args.offset
    mask = ((1 << width) - 1) << offset
    bits = max(8, ((offset + width + 7) // 8) * 8)
    print(f"  Mask: {format(mask, f'0{bits}b')}")
    print(f"  Hex:  0x{mask:0{bits//4}x}")
    print(f"  Dec:  {mask}")
    if args.value:
        v = parse_num(args.value)
        extracted = (v & mask) >> offset
        print(f"  Value & mask >> {offset} = {extracted} (0x{extracted:x})")


def main():
    parser = argparse.ArgumentParser(prog="bitwise", description="Binary/hex/decimal converter and bitwise ops")
    sub = parser.add_subparsers(dest="command")

    p_conv = sub.add_parser("convert", aliases=["c"], help="Convert number between bases")
    p_conv.add_argument("number")
    p_conv.add_argument("-b", "--bits", type=int)

    p_op = sub.add_parser("op", help="Bitwise operation")
    p_op.add_argument("a")
    p_op.add_argument("op", choices=["and", "or", "xor", "nand", "nor", "shl", "shr"])
    p_op.add_argument("b")
    p_op.add_argument("--bits", type=int)

    p_mask = sub.add_parser("mask", help="Generate/apply bitmask")
    p_mask.add_argument("width", type=int)
    p_mask.add_argument("-o", "--offset", type=int, default=0)
    p_mask.add_argument("-v", "--value")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 1

    cmds = {"convert": cmd_convert, "c": cmd_convert, "op": cmd_op, "mask": cmd_mask}
    return cmds[args.command](args) or 0


if __name__ == "__main__":
    sys.exit(main())
