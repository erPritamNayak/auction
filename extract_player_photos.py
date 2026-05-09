"""
Extract roster headshots from Auction Chase PDF into ./player-photos/
Files: 01.png … 45.png in the same order as index.html `players` (auction order).
Requires: pip install pymupdf
"""
from __future__ import annotations

import fitz

PDF_PATH = r"c:\Users\PritamNayak\AppData\Roaming\Cursor\User\workspaceStorage\3aa1d22bdf05cf3b53f67c7e7625f5a2\pdfs\8cfe1501-a360-4163-8321-03676ef98615\players-print-1778323979326.pdf"
OUT_DIR = "player-photos"

# Auction index (0..44) -> PDF roster row number (1..45). Must match index.html `players` order.
AUCTION_TO_PDF = [
    6, 29, 22, 12, 42, 45, 31, 16, 35, 24, 4, 11, 36, 10, 41, 27, 30, 9, 13, 20, 23, 17, 40, 18, 1, 19, 43, 25, 15, 44, 39, 37, 28, 26, 38, 32, 34, 14, 3, 21, 5, 7, 33, 8, 2,
]


def row_near_rect(page: fitz.Page, r: fitz.Rect) -> int | None:
    wy = (r.y0 + r.y1) / 2
    words = page.get_text("words")
    best = None
    bestd = 999.0
    for w in words:
        t = w[4]
        if not t.isdigit():
            continue
        n = int(t)
        if n < 1 or n > 45:
            continue
        wyw = (float(w[1]) + float(w[3])) / 2
        d = abs(wyw - wy)
        if d < bestd and float(w[0]) < r.x0 + 5:
            bestd = d
            best = n
    return best


def main() -> None:
    import os

    os.makedirs(OUT_DIR, exist_ok=True)
    doc = fitz.open(PDF_PATH)
    items: list[tuple[int, float, float, int, fitz.Rect]] = []
    for pno in range(len(doc)):
        page = doc[pno]
        for im in page.get_images(full=True):
            xref = im[0]
            for r in page.get_image_rects(xref):
                items.append((pno, r.y0, r.x0, xref, r))
    seen: set[int] = set()
    uniq: list[tuple[int, float, float, int, fitz.Rect]] = []
    for t in sorted(items, key=lambda x: (x[0], x[1], x[2])):
        if t[3] in seen:
            continue
        seen.add(t[3])
        uniq.append(t)

    pdf_row_to_xref: dict[int, int] = {}
    for pno, _y0, _x0, xref, r in uniq:
        page = doc[pno]
        row = row_near_rect(page, r)
        if row is None:
            continue
        pdf_row_to_xref[row] = xref

    for auction_i, pdf_row in enumerate(AUCTION_TO_PDF):
        slot = f"{auction_i + 1:02d}"
        xref = pdf_row_to_xref.get(pdf_row)
        if xref is None:
            print(f"skip {slot}.png (PDF row {pdf_row} — no photo in PDF)")
            continue
        out = os.path.join(OUT_DIR, f"{slot}.png")
        pix = fitz.Pixmap(doc, xref)
        if pix.n - pix.alpha > 3:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        pix.save(out)
        pix = None
        print(f"wrote {out} (PDF row {pdf_row})")

    doc.close()
    print("done")


if __name__ == "__main__":
    main()
