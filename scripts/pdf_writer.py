"""Minimal hand-built PDF writer (stdlib only, no reportlab)."""

def _pdf_text_stream(lines):
    # One text stream: each line on its own row.
    ops = ["BT /F1 12 Tf 72 720 Td 14 TL"]
    for i, line in enumerate(lines):
        safe = line.replace("(", "\\(").replace(")", "\\)")
        ops.append(f"({safe}) Tj" + (" T*" if i < len(lines) - 1 else ""))
    ops.append("ET")
    return "\n".join(ops).encode("latin-1")


def make_pdf(pages_lines):
    """pages_lines: list of list-of-lines, one entry per page."""
    objects = []  # (number, bytes)
    # 1: catalog, 2: pages, then per page: page obj + content obj, then font.
    n_pages = len(pages_lines)
    page_obj_nums = [3 + 2 * i for i in range(n_pages)]
    content_obj_nums = [4 + 2 * i for i in range(n_pages)]
    font_num = 3 + 2 * n_pages
    kids = " ".join(f"{n} 0 R" for n in page_obj_nums)
    objects.append((1, b"<< /Type /Catalog /Pages 2 0 R >>"))
    objects.append((2, f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>".encode()))
    for i, lines in enumerate(pages_lines):
        stream = _pdf_text_stream(lines)
        objects.append((page_obj_nums[i],
                        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                        f"/Resources << /Font << /F1 {font_num} 0 R >> >> "
                        f"/Contents {content_obj_nums[i]} 0 R >>".encode()))
        objects.append((content_obj_nums[i],
                        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n"
                        + stream + b"\nendstream"))
    objects.append((font_num, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"))
    objects.sort()
    out = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for num, body in objects:
        offsets[num] = len(out)
        out += f"{num} 0 obj\n".encode() + body + b"\nendobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {font_num + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for n in range(1, font_num + 1):
        out += f"{offsets[n]:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {font_num + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n").encode()
    return bytes(out)


