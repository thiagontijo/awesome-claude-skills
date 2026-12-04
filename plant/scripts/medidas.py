#!/usr/bin/env python3
"""PLANT: contas de medida e de material, sempre iguais e sempre arredondando a compra para cima.

Uso (cada comando imprime JSON com o resultado e a conta aberta):
  medidas.py pes "12'-6 1/2\""                         pés e polegadas -> pés decimais
  medidas.py calibrar --pontos 864 --real "12'-0\""     escala de uma folha (pontos do PDF por pé)
  medidas.py conferir-escala --a 864:"12'-0\"" --b 1440:"20'-0\""   duas calibrações, diferença em %
  medidas.py area "0,0 20,0 20,30 0,30"                 área de polígono (pés), fórmula do laço
  medidas.py parede --comp 42.5 --altura 10 --vaos 3x7,3x7 --faces 2
  medidas.py montante --comp 42.5 --altura 10 --espaco 16 --vaos 2 --cantos 2
  medidas.py drywall --area 850 --camadas 1 --chapa 4x10 --perda 10
  medidas.py tinta --area 1700 --demaos 2 --rendimento 350 --perda 5
  medidas.py act --area 1200 --perimetro 140 --modulo 2x2 --por-caixa 16 --perda 5
  medidas.py piso --area 600 --por-caixa 23.4 --perda 7
  medidas.py rodape --perimetro 140 --portas 3,3 --peca 4
  medidas.py frp --comp 60 --altura 4 --vaos 3x4 --painel 4x8 --cantos 4
  medidas.py isolamento --area 850 --por-pacote 88 --perda 5
  medidas.py teste                                      roda os testes das contas
"""
import argparse
import json
import math
import re
import sys
from fractions import Fraction

EPS = 1e-9


def up(x):
    """Arredonda para cima, sem errar por resto de ponto flutuante (40.0000000001 vira 40)."""
    return int(math.ceil(round(x, 6) - EPS))


def r(x, n=4):
    return round(x, n)


# ---------- pés e polegadas ----------
_FT_IN = re.compile(r"""^\s*(?:(?P<ft>\d+(?:[.,]\d+)?)\s*(?:'|ft|’)\s*-?\s*)?(?:(?P<inch>\d+(?:[.,]\d+)?)?\s*(?P<frac>\d+\s*/\s*\d+)?\s*(?:"|in|”|'')?)?\s*$""", re.I)


def pes(texto):
    """'12'-6 1/2"' -> 12.541666...; '25' ou '25,5' (sem marca) -> pés; '6"' -> 0.5; '3/4"' -> 0.0625."""
    s = str(texto).strip()
    if re.fullmatch(r"\d+(?:[.,]\d+)?", s):
        return float(s.replace(",", "."))
    m = _FT_IN.match(s)
    if not m or not any(m.group(g) for g in ("ft", "inch", "frac")):
        raise ValueError(f"medida que não entendi: {texto!r}")
    ft = float(m.group("ft").replace(",", ".")) if m.group("ft") else 0.0
    inch = float(m.group("inch").replace(",", ".")) if m.group("inch") else 0.0
    if m.group("frac"):
        inch += float(Fraction(m.group("frac").replace(" ", "")))
    has_ft_mark = m.group("ft") is not None
    if not has_ft_mark and not re.search(r'("|in|”|\'\')\s*$', s, re.I):
        raise ValueError(f"sem marca de pé ou polegada: {texto!r}")
    return ft + inch / 12.0


def pes_txt(ft):
    """12.5416 -> 12'-6 1/2" (arredonda a 1/16")."""
    total16 = round(ft * 12 * 16)
    f, rest = divmod(total16, 12 * 16)
    inch, six = divmod(rest, 16)
    frac = Fraction(six, 16)
    return f"{f}'-{inch}{(' ' + str(frac)) if frac else ''}\""


# ---------- escala e geometria ----------
def calibrar(pontos, real_ft):
    if real_ft <= 0:
        raise ValueError("cota real tem que ser maior que zero")
    ppf = pontos / real_ft
    # 72 pontos = 1 polegada de papel em tamanho real: pés por polegada de papel
    return {"pontos_por_pe": r(ppf, 6), "pes_por_polegada_papel": r(72 / ppf, 4)}


def conferir_escala(a, b):
    ca, cb = calibrar(*a), calibrar(*b)
    d = abs(ca["pontos_por_pe"] - cb["pontos_por_pe"]) / ((ca["pontos_por_pe"] + cb["pontos_por_pe"]) / 2) * 100
    return {"a": ca, "b": cb, "diferenca_pct": r(d, 3), "ok": d <= 0.5,
            "regra": "as duas calibrações têm que bater com até 0,5%"}


def area_poligono(pts):
    if len(pts) < 3:
        raise ValueError("polígono precisa de 3 pontos ou mais")
    s = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        s += x1 * y2 - x2 * y1
    per = sum(math.dist(p, q) for p, q in zip(pts, pts[1:] + pts[:1]))
    return {"area_sf": r(abs(s) / 2), "perimetro_lf": r(per)}


def vaos_area(vaos):
    return sum(w * h for w, h in vaos)


def parede(comp, altura, vaos=(), faces=1):
    bruta = comp * altura
    desc = vaos_area(vaos)
    liq = bruta - desc
    if liq < 0:
        raise ValueError("vãos maiores que a parede: confira as medidas")
    return {"bruta_sf": r(bruta), "vaos_sf": r(desc), "liquida_uma_face_sf": r(liq), "faces": faces,
            "area_a_acabar_sf": r(liq * faces),
            "conta": f"{comp} × {altura} − {r(desc)} = {r(liq)} sf × {faces} face(s)"}


STUD_STOCK = [8, 9, 10, 12, 14, 16, 20]


def montante(comp, altura, espaco_in=16, vaos=0, cantos=0, perda=5, barra_guia=10):
    base = up(comp * 12 / espaco_in) + 1
    total = base + 2 * vaos + 2 * cantos
    com_perda = up(total * (1 + perda / 100))
    stock = next((s for s in STUD_STOCK if s >= altura - EPS), None)
    guia = 2 * comp
    barras = up(guia * (1 + perda / 100) / barra_guia)
    return {"montantes_liquido": total, "montantes_com_perda": com_perda,
            "comprimento_montante_ft": stock if stock else f"acima de 20 ft: emenda pelo detalhe ({altura} ft)",
            "guia_lf": r(guia), "barras_guia": barras, "barra_guia_ft": barra_guia, "perda_pct": perda,
            "conta": f"ceil({comp}×12÷{espaco_in})+1 = {base}; +2×{vaos} vãos +2×{cantos} cantos = {total}"}


def _peca(txt):
    a, b = (float(x) for x in txt.lower().split("x"))
    return a * b


def drywall(area, camadas=1, chapa="4x8", perda=10):
    ca = _peca(chapa)
    com = area * camadas * (1 + perda / 100)
    n = up(com / ca)
    base = area * camadas
    return {"area_liquida_sf": r(base), "perda_pct": perda, "area_com_perda_sf": r(com), "chapa": chapa,
            "chapas": n,
            "fita_lf_regra_mercado": up(base * 370 / 1000),
            "massa_lb_regra_mercado": up(base * 140 / 1000),
            "parafusos_regra_mercado": up(base * 1.0),
            "aviso": "fita, massa e parafuso são regra de mercado: confirmar na ficha do fabricante",
            "conta": f"{r(base)} sf × (1+{perda}%) = {r(com)} ÷ {ca} = {n} chapas"}


def tinta(area, demaos=2, rendimento=350, perda=5):
    gal = area * demaos / rendimento * (1 + perda / 100)
    return {"galoes_exatos": r(gal, 2), "galoes": up(gal), "baldes_5gal_e_galoes": divmod(up(gal), 5),
            "aviso": "rendimento da ficha do produto (350 sf/gal é regra de mercado)",
            "conta": f"{area} × {demaos} ÷ {rendimento} × (1+{perda}%) = {r(gal, 2)} gal"}


def act(area, perimetro, modulo="2x2", por_caixa=16, perda=5, perda_perfil=5):
    pa = _peca(modulo)
    placas = up(area * (1 + perda / 100) / pa)
    principal_lf = area / 4
    out = {"placas": placas, "caixas": up(placas / por_caixa),
           "principal_lf": r(principal_lf), "barras_principal_12ft": up(principal_lf * (1 + perda_perfil / 100) / 12),
           "travessa_4ft": up(area / 8 * (1 + perda_perfil / 100)),
           "cantoneira_lf": r(perimetro), "barras_cantoneira_10ft": up(perimetro * (1 + perda_perfil / 100) / 10),
           "pendurais": up(area / 16), "perda_placa_pct": perda, "perda_perfil_pct": perda_perfil}
    if modulo in ("2x2",):
        out["travessa_2ft"] = up(area / 8 * (1 + perda_perfil / 100))
    out["conta"] = f"{area} × (1+{perda}%) ÷ {pa} = {placas} placas"
    return out


def piso(area, por_caixa, perda=7):
    com = area * (1 + perda / 100)
    return {"area_liquida_sf": r(area), "area_com_perda_sf": r(com), "caixas": up(com / por_caixa),
            "sy_liquido": r(area / 9), "perda_pct": perda,
            "conta": f"{area} × (1+{perda}%) = {r(com)} ÷ {por_caixa} sf/caixa"}


def rodape(perimetro, portas=(), peca=4, perda=5):
    liq = perimetro - sum(portas)
    com = liq * (1 + perda / 100)
    return {"lf_liquido": r(liq), "lf_com_perda": r(com), "pecas": up(com / peca), "peca_ft": peca,
            "conta": f"{perimetro} − {sum(portas)} portas = {r(liq)} lf × (1+{perda}%) ÷ {peca}"}


def frp(comp, altura, vaos=(), painel="4x8", cantos=0, paredes=1, perda=10):
    area = comp * altura - vaos_area(vaos)
    pa = _peca(painel)
    n = up(area * (1 + perda / 100) / pa)
    largura = float(painel.lower().split("x")[0])
    emendas = max(0, up(comp / largura) - paredes)
    return {"area_sf": r(area), "paineis": n, "division_bar_lf": r(emendas * altura),
            "cantos_lf": r(cantos * altura), "cap_lf": r(comp), "perda_pct": perda,
            "conta": f"{comp}×{altura} − vãos = {r(area)} sf × (1+{perda}%) ÷ {pa} = {n} painéis"}


def isolamento(area, por_pacote, perda=5):
    return {"pacotes": up(area * (1 + perda / 100) / por_pacote), "perda_pct": perda,
            "conta": f"{area} × (1+{perda}%) ÷ {por_pacote} sf/pacote"}


# ---------- testes ----------
def teste():
    ok = 0
    def eq(a, b, tol=1e-6):
        nonlocal ok
        assert abs(a - b) <= tol, (a, b)
        ok += 1
    eq(pes("12'-6 1/2\""), 12 + 6.5 / 12)
    eq(pes("12'-6\""), 12.5)
    eq(pes("12' 6\""), 12.5)
    eq(pes("25"), 25)
    eq(pes("25,5"), 25.5)
    eq(pes("6\""), 0.5)
    eq(pes("3/4\""), 0.0625)
    eq(pes("10'"), 10)
    eq(pes("0'-11 3/8\""), 11.375 / 12)
    assert pes_txt(12.541666666) == "12'-6 1/2\""; ok += 1
    c = calibrar(864, 12)  # 1/4" = 1'-0": 72 pt/in, 4 ft/in -> 18 pt/ft
    eq(c["pontos_por_pe"], 72); eq(c["pes_por_polegada_papel"], 1)
    c = calibrar(18 * 20, 20); eq(c["pes_por_polegada_papel"], 4)
    k = conferir_escala((360, 20), (361, 20)); assert k["ok"]; ok += 1
    k = conferir_escala((360, 20), (366, 20)); assert not k["ok"]; ok += 1
    a = area_poligono([(0, 0), (20, 0), (20, 30), (0, 30)]); eq(a["area_sf"], 600); eq(a["perimetro_lf"], 100)
    a = area_poligono([(0, 0), (40, 0), (40, 30), (20, 30), (20, 15), (0, 15)]); eq(a["area_sf"], 900)
    p = parede(42.5, 10, [(3, 7), (3, 7)], faces=2); eq(p["liquida_uma_face_sf"], 383); eq(p["area_a_acabar_sf"], 766)
    m = montante(10, 10, 16, 0, 0); assert m["montantes_liquido"] == 9; ok += 1  # 120/16=7.5 -> 8 +1
    m = montante(16, 9.5, 16, 1, 2); assert m["montantes_liquido"] == 13 + 2 + 4 and m["comprimento_montante_ft"] == 10; ok += 1
    assert montante(16, 10, 16)["montantes_liquido"] == 13; ok += 1  # 192/16 = 12 exato -> 12 +1
    assert montante(10, 10)["barras_guia"] == 3; ok += 1  # 20 lf × 1.05 = 21 ÷ 10 -> 3
    d = drywall(1000, 1, "4x8", 10); assert d["chapas"] == 35; ok += 1  # 1100/32 = 34.375 -> 35
    d = drywall(1163.636363, 1, "4x10", 10); assert d["chapas"] == 32; ok += 1  # 1280/40 = 32 exato
    t = tinta(1700, 2, 350, 5); assert t["galoes"] == 11; ok += 1  # 10.2
    q = act(1200, 140, "2x2", 16, 5); assert q["placas"] == 315 and q["caixas"] == 20 and q["pendurais"] == 75; ok += 1
    assert piso(600, 23.4, 7)["caixas"] == 28; ok += 1  # 642/23.4 = 27.4
    rd = rodape(140, [3, 3], 4, 5); eq(rd["lf_liquido"], 134); assert rd["pecas"] == 36; ok += 1  # 140.7/4 = 35.2
    f = frp(60, 4, [(3, 4)], "4x8", 4); eq(f["area_sf"], 228); assert f["paineis"] == 8; ok += 1  # 250.8/32 = 7.8
    print(json.dumps({"testes_ok": ok}))


# ---------- linha de comando ----------
def _vaos(s):
    if not s:
        return []
    return [tuple(pes(x) if not re.fullmatch(r"\d+(?:\.\d+)?", x) else float(x) for x in v.lower().split("x")) for v in s.split(",")]


def _num(s):
    return pes(s)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("pes"); x.add_argument("texto", nargs="+")
    x = sp.add_parser("calibrar"); x.add_argument("--pontos", type=float, required=True); x.add_argument("--real", required=True)
    x = sp.add_parser("conferir-escala"); x.add_argument("--a", required=True); x.add_argument("--b", required=True)
    x = sp.add_parser("area"); x.add_argument("pontos", help='"x,y x,y ..." em pés')
    x = sp.add_parser("parede"); x.add_argument("--comp", type=_num, required=True); x.add_argument("--altura", type=_num, required=True); x.add_argument("--vaos", default=""); x.add_argument("--faces", type=int, default=1)
    x = sp.add_parser("montante"); x.add_argument("--comp", type=_num, required=True); x.add_argument("--altura", type=_num, required=True); x.add_argument("--espaco", type=float, default=16); x.add_argument("--vaos", type=int, default=0); x.add_argument("--cantos", type=int, default=0); x.add_argument("--perda", type=float, default=5)
    x = sp.add_parser("drywall"); x.add_argument("--area", type=float, required=True); x.add_argument("--camadas", type=int, default=1); x.add_argument("--chapa", default="4x8"); x.add_argument("--perda", type=float, default=10)
    x = sp.add_parser("tinta"); x.add_argument("--area", type=float, required=True); x.add_argument("--demaos", type=int, default=2); x.add_argument("--rendimento", type=float, default=350); x.add_argument("--perda", type=float, default=5)
    x = sp.add_parser("act"); x.add_argument("--area", type=float, required=True); x.add_argument("--perimetro", type=float, required=True); x.add_argument("--modulo", default="2x2"); x.add_argument("--por-caixa", type=int, default=16); x.add_argument("--perda", type=float, default=5)
    x = sp.add_parser("piso"); x.add_argument("--area", type=float, required=True); x.add_argument("--por-caixa", type=float, required=True); x.add_argument("--perda", type=float, default=7)
    x = sp.add_parser("rodape"); x.add_argument("--perimetro", type=float, required=True); x.add_argument("--portas", default=""); x.add_argument("--peca", type=float, default=4); x.add_argument("--perda", type=float, default=5)
    x = sp.add_parser("frp"); x.add_argument("--comp", type=_num, required=True); x.add_argument("--altura", type=_num, required=True); x.add_argument("--vaos", default=""); x.add_argument("--painel", default="4x8"); x.add_argument("--cantos", type=int, default=0); x.add_argument("--paredes", type=int, default=1); x.add_argument("--perda", type=float, default=10)
    x = sp.add_parser("isolamento"); x.add_argument("--area", type=float, required=True); x.add_argument("--por-pacote", type=float, required=True); x.add_argument("--perda", type=float, default=5)
    sp.add_parser("teste")
    a = ap.parse_args(argv)
    if a.cmd == "teste":
        return teste()
    if a.cmd == "pes":
        out = [{"texto": t, "pes": r(pes(t), 6), "volta": pes_txt(pes(t))} for t in a.texto]
    elif a.cmd == "calibrar":
        out = calibrar(a.pontos, pes(a.real))
    elif a.cmd == "conferir-escala":
        sp_ = lambda s: (float(s.split(":", 1)[0]), pes(s.split(":", 1)[1]))
        out = conferir_escala(sp_(a.a), sp_(a.b))
    elif a.cmd == "area":
        pts = [tuple(float(v) for v in p.split(",")) for p in a.pontos.split()]
        out = area_poligono(pts)
    elif a.cmd == "parede":
        out = parede(a.comp, a.altura, _vaos(a.vaos), a.faces)
    elif a.cmd == "montante":
        out = montante(a.comp, a.altura, a.espaco, a.vaos, a.cantos, a.perda)
    elif a.cmd == "drywall":
        out = drywall(a.area, a.camadas, a.chapa, a.perda)
    elif a.cmd == "tinta":
        out = tinta(a.area, a.demaos, a.rendimento, a.perda)
    elif a.cmd == "act":
        out = act(a.area, a.perimetro, a.modulo, a.por_caixa, a.perda)
    elif a.cmd == "piso":
        out = piso(a.area, a.por_caixa, a.perda)
    elif a.cmd == "rodape":
        out = rodape(a.perimetro, [pes(p) if not re.fullmatch(r"\d+(?:\.\d+)?", p) else float(p) for p in a.portas.split(",") if p], a.peca, a.perda)
    elif a.cmd == "frp":
        out = frp(a.comp, a.altura, _vaos(a.vaos), a.painel, a.cantos, a.paredes, a.perda)
    elif a.cmd == "isolamento":
        out = isolamento(a.area, a.por_pacote, a.perda)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except ValueError as e:
        print(json.dumps({"erro": str(e)}, ensure_ascii=False))
        sys.exit(1)
