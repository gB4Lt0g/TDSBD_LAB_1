import sys
import argparse
from pathlib import Path
import unicodedata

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

def strip_punct_edges(s: str) -> str:
    """Обрізає початкові/кінцеві символи класів Unicode 'P*' (punctuation) і 'S*' (symbols)."""
    if not s:
        return s
    i, j = 0, len(s)
    # лівий бік
    while i < j:
        cat = unicodedata.category(s[i])
        if cat and (cat[0] == 'P' or cat[0] == 'S'):
            i += 1
            continue
        break
    # правий бік
    while j > i:
        cat = unicodedata.category(s[j-1])
        if cat and (cat[0] == 'P' or cat[0] == 'S'):
            j -= 1
            continue
        break
    return s[i:j]

def normalize_word(word: str) -> str:
    """Нормалізація: обрізати крапки/коми/лапки навколо, обрізати пробіли, привести до casefold."""
    w = word.strip()
    w = strip_punct_edges(w)
    w = w.strip()
    if not w:
        return ''
    return w.casefold()

def run_mapper(inpath: str, outpath: str):
    data = read_input_bytes(inpath)
    if not data:
        write_output("", outpath)
        return
    text = decode_bytes(data)
    out_lines = []
    for line in text.splitlines():
        for raw_word in line.strip().split():
            norm = normalize_word(raw_word)
            if norm:
                out_lines.append(f"{norm}\t1")
    out_text = ("\n".join(out_lines) + ("\n" if out_lines else ""))
    write_output(out_text, outpath)

def parse_args():
    p = argparse.ArgumentParser(description="Simple mapper with punctuation-trimming")
    p.add_argument('-i', '--input', default='-', help="input file (default: stdin); use '-' for stdin")
    p.add_argument('-o', '--output', default='-', help="output file (default: stdout); use '-' for stdout")
    return p.parse_args()

def main():
    args = parse_args()
    run_mapper(args.input, args.output)

if __name__ == "__main__":
    main()