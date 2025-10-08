import sys
import argparse
from pathlib import Path

ENCODINGS_TO_TRY = ['utf-8', 'utf-8-sig', 'utf-16', 'utf-16le', 'utf-16be', 'cp1251', 'latin-1']

def detect_bom(b: bytes):
    if b.startswith(b'\xff\xfe') or b.startswith(b'\xfe\xff'):
        return 'utf-16'
    if b.startswith(b'\xef\xbb\xbf'):
        return 'utf-8-sig'
    return None

def decode_bytes(b: bytes) -> str:
    bom = detect_bom(b[:4])
    if bom:
        try:
            return b.decode(bom)
        except Exception:
            pass
    for enc in ENCODINGS_TO_TRY:
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode('utf-8', errors='replace')

def read_all_lines_from_file(path: str):
    raw = Path(path).read_bytes()
    return decode_bytes(raw).splitlines()

def read_lines_from_stdin():
    raw = sys.stdin.buffer.read()
    if not raw:
        return []
    return decode_bytes(raw).splitlines()

def write_output(lines, outpath: str):
    text = ("\n".join(lines) + ("\n" if lines else ""))
    if outpath is None or outpath == '-':
        sys.stdout.buffer.write(text.encode('utf-8'))
    else:
        Path(outpath).write_text(text, encoding='utf-8', newline='\n')

# ---------- custom merge-sort (bottom-up) ----------
def merge_two(left, right, keyfunc):
    """Merge two sorted lists of tuples (key, line) by keyfunc."""
    i = j = 0
    merged = []
    while i < len(left) and j < len(right):
        if keyfunc(left[i]) <= keyfunc(right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])
    return merged

def merge_sort_iterative(seq, keyfunc):
    """
    Iterative bottom-up merge sort.
    seq: list of items
    keyfunc: function(item) -> comparable key
    Returns new sorted list (does not call built-in sort).
    """
    n = len(seq)
    if n <= 1:
        return list(seq)
    width = 1
    src = list(seq)
    # temp will be used to store merged runs
    while width < n:
        dst = []
        for i in range(0, n, 2 * width):
            left = src[i:i+width]
            right = src[i+width:i+2*width]
            if not right:
                # only left remains, append as is
                dst.extend(left)
            else:
                dst.extend(merge_two(left, right, keyfunc))
        src = dst
        width *= 2
    return src

# --------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="Simple shuffle (sort by key) without using Python sort()")
    p.add_argument('-i', '--input', action='append', default=[], help="input file(s); repeatable; omit to read stdin")
    p.add_argument('-o', '--output', default='-', help="output file (default stdout)")
    args = p.parse_args()

    all_lines = []
    if not args.input:
        all_lines = read_lines_from_stdin()
    else:
        for fname in args.input:
            pth = Path(fname)
            if not pth.exists():
                print(f"File not found: {fname}", file=sys.stderr)
                sys.exit(2)
            all_lines.extend(read_all_lines_from_file(fname))

    # build pairs (key, original_line)
    pairs = []
    for ln in all_lines:
        if not ln:
            continue
        key = ln.split('\t', 1)[0]
        pairs.append((key, ln))

    # use our custom merge-sort (no builtin sort)
    sorted_pairs = merge_sort_iterative(pairs, keyfunc = lambda kv: kv[0])

    out_lines = [ln for _, ln in sorted_pairs]
    write_output(out_lines, args.output)

if __name__ == "__main__":
    main()