"""Gera a animação ASCII a partir de uma receita. Mesma imagem + mesma receita = mesmo arquivo.
uso: python gerar.py receita.json --saida PASTA     |     python gerar.py --editor ARQUIVO.html"""
import argparse, base64, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

AQUI = Path(__file__).resolve().parent
CAMPOS = {"imagem", "colunas", "efeitos", "particulas", "quantidade", "mouse", "entrada", "rolagem", "fundo"}


class Erro(Exception):
    pass


def node(*a):
    r = subprocess.run(["node", str(AQUI / "quadros.js"), *map(str, a)], capture_output=True)
    if r.returncode:
        raise Erro("node falhou: " + r.stderr.decode("utf8", "replace"))
    return r.stdout


def numero(v, a, b, nome):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not a <= v <= b:
        raise Erro(f"{nome} deve ser um número de {a} a {b}; veio {v!r}")
    return v


def conhecidos(d, aceitos, onde):
    if not isinstance(d, dict):
        raise Erro(f"{onde}: esperado um objeto")
    if set(d) - aceitos:
        raise Erro(f"{onde}: campo desconhecido {sorted(set(d) - aceitos)}; aceitos: {sorted(aceitos)}")


def regiao(r, img, base, onde):
    """Região em porcentagem da imagem (0 a 100) -> máscara L de 0/255."""
    conhecidos(r, {"tudo", "elipse", "retangulo", "poligono", "mascara", "cor", "tolerancia"}, onde)
    w, h = img.size
    formas = [k for k in ("tudo", "elipse", "retangulo", "poligono", "mascara") if k in r]
    if len(formas) != 1:
        raise Erro(f"{onde}: use exatamente uma forma (tudo, elipse, retangulo, poligono ou mascara)")
    f, m = formas[0], Image.new("L", (w, h), 0)
    p, d = r[f], ImageDraw.Draw(m)
    if f == "tudo":
        m.paste(255, (0, 0, w, h))
    elif f == "mascara":
        m = Image.open(base / p).convert("L").resize((w, h), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    else:
        pts = p if f == "poligono" else [p]
        if f != "poligono" and len(p) != 4 or f == "poligono" and (len(p) < 3 or any(len(q) != 2 for q in p)):
            raise Erro(f"{onde}: {f} com quantidade errada de números")
        for q in pts:
            for v in q:
                numero(v, -100, 200, f"{onde}.{f}")
        if f == "elipse":
            x, y, a, b = p
            d.ellipse(((x - a) * w / 100, (y - b) * h / 100, (x + a) * w / 100, (y + b) * h / 100), fill=255)
        elif f == "retangulo":
            if p[2] <= p[0] or p[3] <= p[1]:
                raise Erro(f"{onde}: retangulo é [esquerda, topo, direita, base]")
            d.rectangle((p[0] * w / 100, p[1] * h / 100, p[2] * w / 100 - 1, p[3] * h / 100 - 1), fill=255)
        else:
            d.polygon([(x * w / 100, y * h / 100) for x, y in p], fill=255)
    if "cor" in r:  # só os pontos parecidos com esta cor
        c = str(r["cor"]).lstrip("#")
        try:
            alvo = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
        except ValueError:
            raise Erro(f"{onde}: cor deve ser como #3a7bd5")
        tol = numero(r.get("tolerancia", 60), 1, 442, f"{onde}.tolerancia") ** 2
        a, b = m.load(), img.convert("RGB").load()
        for y in range(h):
            for x in range(w):
                if sum((i - j) ** 2 for i, j in zip(b[x, y], alvo)) > tol:
                    a[x, y] = 0
    return m


def preparar(rec, base):
    conhecidos(rec, CAMPOS, "receita")
    info = json.loads(node("info"))
    if "imagem" not in rec:
        raise Erro("receita: falta o campo imagem")
    caminho = base / rec["imagem"]
    if not caminho.is_file():
        raise Erro(f"imagem não encontrada: {caminho}")
    img = ImageOps.exif_transpose(Image.open(caminho)).convert("RGBA")
    w = int(numero(rec.get("colunas", 130), 40, 240, "colunas"))
    h = max(10, round(w * img.height / img.width))
    if h > 300:
        raise Erro(f"imagem alta demais ({h} linhas; máximo 300): recorte ou reduza colunas")
    img = img.resize((w, h), Image.BOX)
    efeitos = rec.get("efeitos", [])
    if len(efeitos) > 7:
        raise Erro("máximo de 7 efeitos por receita")
    marcas, camadas, avisos = [0] * (w * h), [], []
    for k, e in enumerate(efeitos):
        onde = f"efeitos[{k}]"
        conhecidos(e, {"tipo", "forca", "velocidade", "onde", "exceto"}, onde)
        if e.get("tipo") not in info["efeitos"]:
            raise Erro(f"{onde}: tipo {e.get('tipo')!r} não existe; aceitos: {info['efeitos']}")
        camadas.append({"tipo": e["tipo"], "forca": numero(e.get("forca", 1), 0, 3, onde + ".forca"),
                        "vel": numero(e.get("velocidade", 1), 0.1, 4, onde + ".velocidade")})
        if not e.get("onde"):
            raise Erro(f"{onde}: diga onde o efeito acontece (lista de regiões)")
        dentro = [regiao(r, img, base, f"{onde}.onde[{i}]").tobytes() for i, r in enumerate(e["onde"])]
        fora = [regiao(r, img, base, f"{onde}.exceto[{i}]").tobytes() for i, r in enumerate(e.get("exceto", []))]
        n = 0
        for i in range(w * h):
            if any(m[i] for m in dentro) and not any(m[i] for m in fora):
                marcas[i] |= 1 << k
                n += 1
        if not n:
            raise Erro(f"{onde}: a região não pega nenhum ponto da imagem")
        avisos.append(f"{e['tipo']}: {100 * n / (w * h):.1f}% da imagem")
    part = rec.get("particulas")
    if part is not None and part not in info["particulas"]:
        raise Erro(f"particulas {part!r} não existe; aceitas: {info['particulas']}")
    for c in ("mouse", "entrada", "rolagem"):
        if not isinstance(rec.get(c, False), bool):
            raise Erro(f"{c} deve ser true ou false")
    dados, px = bytearray(), img.tobytes()
    for i in range(w * h):
        r, g, b, a = px[i * 4:i * 4 + 4]
        dados += bytes((r, g, b, marcas[i] | (128 if a < 110 else 0)))
    return {"w": w, "h": h, "camadas": camadas, "particulas": part,
            "quantidade": numero(rec.get("quantidade", 1), 0.1, 3, "quantidade"), "mouse": rec.get("mouse", True),
            "entrada": rec.get("entrada", False), "rolagem": rec.get("rolagem", False),
            "d": base64.b64encode(dados).decode()}, avisos


def motor():
    return (AQUI / "motor.js").read_text("utf8").split("\nif(typeof module")[0]


def trecho(o):
    j = json.dumps({k: v for k, v in o.items() if k != "d"}, sort_keys=True, separators=(",", ":"))
    ident = "ascii-" + hashlib.sha256((motor() + j + o["d"]).encode()).hexdigest()[:10]
    return (f'<canvas id="{ident}" style="display:block;width:100%;height:auto"></canvas>\n<script>(()=>{{\n{motor()}\n'
            f"const o={j};o.d=Uint8Array.from(atob('{o['d']}'),c=>c.charCodeAt(0));\n"
            f"ASCII.monta(document.getElementById('{ident}'),o);\n}})()</script>\n")


def quadros(o, tempos):
    fd, nome = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(o, f)
        cru = node(nome, *tempos)
    finally:
        os.unlink(nome)
    n = o["w"] * o["h"] * 256
    return [cru[i * n:(i + 1) * n] for i in range(len(tempos))]


def gerar(receita, saida):
    receita, saida = Path(receita), Path(saida)
    rec = json.loads(receita.read_text("utf8"))
    o, avisos = preparar(rec, receita.resolve().parent)
    t = trecho(o)
    fundo = rec.get("fundo", "#0a0d12")
    if not (isinstance(fundo, str) and len(fundo) == 7 and fundo[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in fundo[1:])):
        raise Erro("fundo deve ser como #0a0d12")
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "trecho.html").write_text(t, "utf8", newline="\n")
    (saida / "pagina.html").write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Prévia</title><body style="margin:0;background:{fundo}">\n{t}</body></html>\n', "utf8", newline="\n")
    W, H = o["w"] * 8, o["h"] * 8
    folha = Image.new("RGB", (W * 3, H), fundo)
    for i, q in enumerate(quadros(o, [0, 1, 2.5])):
        im = Image.frombytes("RGBA", (W, H), q)
        folha.paste(im, (i * W, 0), im)
    folha.thumbnail((2400, 1600), Image.BOX)
    folha.save(saida / "previa.png")
    kb = len(t.encode()) / 1024
    if kb > 200:
        avisos.append(f"ATENÇÃO: {kb:.0f} KB; reduza colunas para a página carregar mais rápido")
    return {"grade": f"{o['w']}x{o['h']}", "kb": round(kb), "sha256": hashlib.sha256(t.encode()).hexdigest(), "avisos": avisos, "saida": str(saida)}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); sys.stderr.reconfigure(encoding="utf8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("receita", nargs="?"); p.add_argument("--saida"); p.add_argument("--editor")
    a = p.parse_args()
    try:
        if a.editor:
            Path(a.editor).write_text((AQUI / "editor.modelo.html").read_text("utf8").replace("/*MOTOR*/", motor()), "utf8", newline="\n")
            print("editor:", a.editor)
        elif a.receita and a.saida:
            print(json.dumps(gerar(a.receita, a.saida), ensure_ascii=False, indent=1))
        else:
            p.error("informe receita.json e --saida, ou --editor")
    except (Erro, OSError, json.JSONDecodeError) as e:
        sys.exit(f"ERRO: {e}")
