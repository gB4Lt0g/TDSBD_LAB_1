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

def main():
    p = argparse.ArgumentParser(description="Simple shuffle (sort by key)")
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

    # normalize and sort by key (before first TAB)
    pairs = []
    for ln in all_lines:
        if not ln:
            continue
        key = ln.split('\t', 1)[0]
        pairs.append((key, ln))
    pairs.sort(key=lambda kv: kv[0])
    out_lines = [ln for _, ln in pairs]
    write_output(out_lines, args.output)

if __name__ == "__main__":
    main()