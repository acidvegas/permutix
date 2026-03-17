#!/usr/bin/env python3
# Permutation Generator - Developed by acidvegas in Python (https://github.com/acidvegas)

import argparse, string, sys

CHARSETS = {
    'alpha'      : string.ascii_letters,
    'alphanum'   : string.ascii_letters + string.digits,
    'alphanumsym': string.ascii_letters + string.digits + string.punctuation,
}
DEFAULT_CHARSET = CHARSETS['alphanumsym']

def index_to_str(i, charset, start_len):
    base = len(charset)
    length = start_len
    span = base ** length
    while i >= span:
        i -= span
        length += 1
        span = base ** length
    out = [''] * length
    for p in range(length - 1, -1, -1):
        i, r = divmod(i, base)
        out[p] = charset[r]
    return ''.join(out)

def str_to_index(s, charset, start_len):
    base = len(charset)
    offset = sum(base ** l for l in range(start_len, len(s)))
    val = 0
    for c in s:
        val = val * base + charset.index(c)
    return offset + val

def total_count(base, start, max_len):
    return sum(base ** n for n in range(start, max_len + 1))

def permute(charset, start=1, max_len=None, resume=None):
    base = len(charset)
    last = base - 1
    bwrite = sys.stdout.buffer.write
    cbytes = charset.encode()
    first_byte = cbytes[0]
    BATCH = 200000

    start_index = str_to_index(resume, charset, start) if resume else 0
    odo = [charset.index(c) for c in index_to_str(start_index, charset, start)]
    tail = len(odo) - 1
    ob = bytearray(cbytes[d] for d in odo)
    remaining = total_count(base, start, max_len) - start_index if max_len else float('inf')

    while remaining > 0:
        batch = min(BATCH, remaining)
        remaining -= batch
        buf = bytearray()
        for _ in range(batch):
            buf += ob
            buf += b'\n'
            if odo[tail] < last:
                odo[tail] += 1
                ob[tail] = cbytes[odo[tail]]
            else:
                odo[tail] = 0
                ob[tail] = first_byte
                p = tail - 1
                while p >= 0:
                    if odo[p] < last:
                        odo[p] += 1
                        ob[p] = cbytes[odo[p]]
                        break
                    odo[p] = 0
                    ob[p] = first_byte
                    p -= 1
                else:
                    odo.append(0)
                    ob.append(first_byte)
                    tail += 1
        bwrite(buf)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', type=int, default=1)
    ap.add_argument('--max', dest='max_len', type=int)
    ap.add_argument('--charset', default=None)
    ap.add_argument('--resume')
    group = ap.add_mutually_exclusive_group()
    group.add_argument('--alpha', action='store_const', const='alpha', dest='preset')
    group.add_argument('--alphanum', action='store_const', const='alphanum', dest='preset')
    group.add_argument('--alphanumsym', action='store_const', const='alphanumsym', dest='preset')
    args = ap.parse_args()
    charset = args.charset or CHARSETS.get(args.preset, DEFAULT_CHARSET)
    permute(charset, args.start, args.max_len, args.resume)
