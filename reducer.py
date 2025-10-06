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

def read_input_bytes(path: str) -> bytes:
    if path is None or path == '-':
        return sys.stdin.buffer.read()
    return Path(path).read_bytes()

def write_output(text: str, outpath: str):
    if outpath is None or outpath == '-':
        sys.stdout.buffer.write(text.encode('utf-8'))
    else:
        Path(outpath).write_text(text, encoding='utf-8', newline='\n')

def run_reducer(inpath: str, outpath: str):
    data = read_input_bytes(inpath)
    if not data:
        write_output("", outpath)
        return
    text = decode_bytes(data)
    prev = None
    total = 0
    out_lines = []
    for line in text.splitlines():
        if not line:
            continue
        parts = line.split('\t', 1)
        if len(parts) == 1:
            word = parts[0]; count = 0
        else:
            word, cnt = parts[0], parts[1]
            try:
                count = int(cnt)
            except Exception:
                continue
        if prev is None:
            prev = word; total = count
        elif word == prev:
            total += count
        else:
            out_lines.append(f"{prev}\t{total}")
            prev = word; total = count
    if prev is not None:
        out_lines.append(f"{prev}\t{total}")
    out_text = ("\n".join(out_lines) + ("\n" if out_lines else ""))
    write_output(out_text, outpath)

def parse_args():
    p = argparse.ArgumentParser(description="Simple reducer")
    p.add_argument('-i', '--input', default='-', help="input file (default stdin); use '-' for stdin")
    p.add_argument('-o', '--output', default='-', help="output file (default stdout); use '-' for stdout")
    return p.parse_args()

def main():
    args = parse_args()
    run_reducer(args.input, args.output)

if __name__ == "__main__":
    main()