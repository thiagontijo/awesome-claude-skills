#!/usr/bin/env python3
"""PLANT: esboço 3D grátis (isométrico) a partir das medidas, para mostrar no Lance.

Uso:
  esboco3d.py entrada.json saida.jpg [--base64 saida.txt]

entrada.json:
{
  "titulo": "Valvoline MEC - interior",
  "ambientes": [
    {"nome": "Lobby", "pontos": [[0,0],[20,0],[20,30],[0,30]], "altura": 10, "piso": "LVT"},
    {"nome": "Bay", "pontos": [[20,0],[60,0],[60,30],[20,30]], "altura": 14}
  ],
  "paredes": [ {"de": [20,0], "ate": [20,30], "altura": 10} ]      (opcional: paredes internas extras)
}
Pontos em pés, na mesma origem para todos os ambientes. Cada ambiente vira piso colorido, paredes
transparentes na altura do forro, nome e área no meio. Com --base64 grava o data URL pronto para o Lance
(esbocos/<pacote>.imgs). A imagem sai com no máximo ~500 KB.
"""
import argparse
import base64
import io
import json
import math
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

CORES = ["#1b6c80", "#a86f0c", "#4b7f52", "#7a4e8c", "#b5543c", "#3d6aa8", "#8a8a3a", "#5e5e5e"]


def area(pts):
    s = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))
    return abs(s) / 2


def desenhar(d, saida, b64=None):
    fig = plt.figure(figsize=(10, 7.5), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    xs, ys, zs = [], [], [0]
    for i, amb in enumerate(d.get("ambientes", [])):
        pts = [tuple(map(float, p)) for p in amb["pontos"]]
        h = float(amb.get("altura", 9))
        cor = CORES[i % len(CORES)]
        ax.add_collection3d(Poly3DCollection([[(x, y, 0) for x, y in pts]], facecolor=cor, alpha=0.55, edgecolor="#222", linewidths=0.8))
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            ax.add_collection3d(Poly3DCollection([[(x1, y1, 0), (x2, y2, 0), (x2, y2, h), (x1, y1, h)]], facecolor=cor, alpha=0.12, edgecolor="#444", linewidths=0.5))
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        rotulo = f"{amb.get('nome', '')}\n{area(pts):,.0f} sf · h {h:g}'"
        if amb.get("piso"):
            rotulo += f"\n{amb['piso']}"
        ax.text(cx, cy, 0.2, rotulo, fontsize=8, ha="center", va="center", color="#111")
        xs += [p[0] for p in pts]; ys += [p[1] for p in pts]; zs.append(h)
    for w in d.get("paredes", []):
        (x1, y1), (x2, y2), h = w["de"], w["ate"], float(w.get("altura", 9))
        ax.add_collection3d(Poly3DCollection([[(x1, y1, 0), (x2, y2, 0), (x2, y2, h), (x1, y1, h)]], facecolor="#999", alpha=0.35, edgecolor="#333", linewidths=0.6))
        xs += [x1, x2]; ys += [y1, y2]; zs.append(h)
    if not xs:
        raise ValueError("nenhum ambiente na entrada")
    dx, dy = max(max(xs) - min(xs), 1), max(max(ys) - min(ys), 1)
    dz = max(zs) * 1.1
    ax.set_xlim(min(xs), max(xs)); ax.set_ylim(min(ys), max(ys)); ax.set_zlim(0, dz)
    ax.set_box_aspect((dx, dy, max(dz, max(dx, dy) * 0.15)))  # escala real em x e y; altura nunca some
    ax.view_init(elev=32, azim=-55)
    ax.set_xlabel("ft"); ax.set_ylabel("ft"); ax.set_zticks([])
    total = sum(area([tuple(map(float, p)) for p in a["pontos"]]) for a in d.get("ambientes", []))
    ax.set_title(f"{d.get('titulo', 'Esboço 3D')}\nÁrea total {total:,.0f} sf · esboço PLANT (medidas da planta)", fontsize=11)
    buf = io.BytesIO()
    for q in (85, 70, 55, 40):
        buf = io.BytesIO()
        fig.savefig(buf, format="jpg", pil_kwargs={"quality": q}, bbox_inches="tight")
        if buf.tell() <= 500_000:
            break
    plt.close(fig)
    data = buf.getvalue()
    with open(saida, "wb") as f:
        f.write(data)
    out = {"imagem": saida, "kb": round(len(data) / 1024), "area_total_sf": round(total, 1)}
    if b64:
        with open(b64, "w") as f:
            f.write("data:image/jpeg;base64," + base64.b64encode(data).decode())
        out["data_url"] = b64
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("saida"); ap.add_argument("--base64")
    a = ap.parse_args()
    with open(a.entrada) as f:
        desenhar(json.load(f), a.saida, a.base64)
