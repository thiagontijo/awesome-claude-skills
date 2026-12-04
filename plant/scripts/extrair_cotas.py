#!/usr/bin/env python3
"""PLANT: lista, por página do PDF, o tamanho da folha, a escala impressa, as cotas (pés e polegadas) e os
títulos de tabelas, cada um com a posição em pontos. Serve para achar cotas e conferir a escala sem chutar.

Uso:
  extrair_cotas.py planta.pdf                 resumo de todas as páginas (JSON)
  extrair_cotas.py planta.pdf --pagina 3      só a página 3 (contando de 1)
  extrair_cotas.py planta.pdf --png 3 --dpi 110 --saida folha3.png    renderiza a página para olhar

Precisa de pdfplumber (pip install pdfplumber). O texto só sai de PDF vetorial; PDF escaneado não tem texto:
aí olhe a imagem e leia as cotas, marcando a origem como "lido na imagem".
"""
import argparse
import json
import re
import sys

COTA = re.compile(r"""(?<![\d/])(?:\d+\s*'\s*-?\s*\d+(?:\s+\d+/\d+)?\s*"|\d+\s*'(?!\w)|\d+(?:\s+\d+/\d+)?\s*"(?!\w))""")
ESCALA = re.compile(r"""(\d+(?:/\d+)?\s*"\s*=\s*\d+\s*'\s*-?\s*\d*\s*"?|SCALE\s*:?\s*[^\n]{0,30}|NTS|NOT TO SCALE)""", re.I)
TABELAS = re.compile(r"(PARTITION|WALL)\s+TYPES?|FINISH\s+SCHEDULE|ROOM\s+FINISH|DOOR\s+SCHEDULE|WINDOW\s+SCHEDULE|REFLECTED\s+CEILING|SHEET\s+INDEX|DRAWING\s+INDEX|LEGEND|GENERAL\s+NOTES", re.I)


def palavras_em_linhas(page):
    """Junta as palavras da mesma linha (pdfplumber separa 12' e 6")."""
    ws = page.extract_words(keep_blank_chars=False, use_text_flow=True, extra_attrs=["size"])
    linhas = []
    for w in sorted(ws, key=lambda w: (round(w["top"]), w["x0"])):
        if linhas and abs(linhas[-1]["top"] - w["top"]) < 2 and w["x0"] - linhas[-1]["x1"] < 6:
            l = linhas[-1]
            l["text"] += " " + w["text"]
            l["x1"] = w["x1"]
        else:
            linhas.append({"text": w["text"], "x0": w["x0"], "x1": w["x1"], "top": w["top"], "size": w.get("size")})
    return linhas


def pagina(page, n):
    w_in, h_in = page.width / 72, page.height / 72
    linhas = palavras_em_linhas(page)
    texto = "\n".join(l["text"] for l in linhas)
    cotas = []
    for l in linhas:
        if ESCALA.search(l["text"]):
            continue  # a linha da escala (1/4" = 1'-0") não é cota
        for m in COTA.finditer(l["text"]):
            cotas.append({"cota": m.group(0).strip(), "x": round(l["x0"], 1), "y": round(l["top"], 1)})
    escalas = sorted({m.group(0).strip() for m in ESCALA.finditer(texto)})
    tabelas = sorted({m.group(0).upper() for m in TABELAS.finditer(texto)})
    return {"pagina": n, "folha_pol": f"{w_in:.2f} x {h_in:.2f}",
            "tamanho_real_provavel": any(abs(w_in - a) < 0.3 and abs(h_in - b) < 0.3 for a, b in [(36, 24), (24, 36), (42, 30), (30, 42), (48, 36), (36, 48)]),
            "escalas_impressas": escalas, "tabelas": tabelas, "cotas": cotas[:400], "n_cotas": len(cotas),
            "linhas_vetor": len(page.lines) + len(page.rects), "tem_texto": bool(linhas),
            "aviso": None if linhas else "sem texto: provável PDF escaneado; leia as cotas na imagem"}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--pagina", type=int)
    ap.add_argument("--png", type=int, help="página para renderizar")
    ap.add_argument("--dpi", type=int, default=110)
    ap.add_argument("--saida", default="pagina.png")
    a = ap.parse_args(argv)
    import pdfplumber
    with pdfplumber.open(a.pdf) as pdf:
        if a.png:
            pdf.pages[a.png - 1].to_image(resolution=a.dpi).save(a.saida)
            print(json.dumps({"png": a.saida, "pagina": a.png, "dpi": a.dpi}))
            return
        pags = [a.pagina] if a.pagina else range(1, len(pdf.pages) + 1)
        out = [pagina(pdf.pages[i - 1], i) for i in pags]
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
