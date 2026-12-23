"""python testes/testar.py [--atualizar]  — prova que a skill continua determinística."""
import hashlib, json, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "scripts")); sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf8")
import gerar as G

falhas = 0
def ok(nome, v):
    global falhas
    falhas += not v
    print(("ok    " if v else "FALHA ") + nome)

def recusa(nome, rec, base):
    try:
        G.preparar(rec, base); ok("recusa " + nome, False)
    except G.Erro:
        ok("recusa " + nome, True)

info = json.loads(G.node("info"))
ok("letras em ordem crescente de tinta", all(a < b for a, b in zip(info["cheio"], info["cheio"][1:])))
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    im = Image.new("RGBA", (320, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(240):
        for x in range(20, 320):
            im.putpixel((x, y), ((x * 5 + y) % 256, (y * 3) % 256, (x * y // 40) % 256, 255))
    im.save(t / "a.png")
    ref, atual = AQUI / "referencia.json", {}
    esq = [{"retangulo": [10, 10, 50, 90]}]
    for e in info["efeitos"]:
        o, _ = G.preparar({"imagem": "a.png", "colunas": 60, "efeitos": [{"tipo": e, "onde": esq}]}, t)
        q = G.quadros(o, [0.5, 1.1, 1.7, 2.3])
        ok(f"{e}: se move", len(set(q)) > 1)
        L = 60 * 8 * 4
        ok(f"{e}: não vaza da região", all(q[0][i * L + L // 2:(i + 1) * L] == f[i * L + L // 2:(i + 1) * L] for f in q for i in range(o["h"] * 8)))
        atual[e] = hashlib.sha256(b"".join(q)).hexdigest()
    for p in info["particulas"]:
        o, _ = G.preparar({"imagem": "a.png", "colunas": 60, "particulas": p}, t)
        q = G.quadros(o, [0.5, 1.5]); ok(f"{p}: se move", q[0] != q[1])
        atual[p] = hashlib.sha256(b"".join(q)).hexdigest()
    (t / "r.json").write_text(json.dumps({"imagem": "a.png", "efeitos": [{"tipo": "agua", "onde": esq}], "particulas": "neve", "entrada": True, "rolagem": True}))
    G.gerar(t / "r.json", t / "1"); G.gerar(t / "r.json", t / "2")
    for f in ("trecho.html", "pagina.html", "previa.png"):
        ok(f"{f}: duas gerações idênticas", (t / "1" / f).read_bytes() == (t / "2" / f).read_bytes())
    base = {"imagem": "a.png"}
    recusa("efeito inexistente", {**base, "efeitos": [{"tipo": "explodir", "onde": esq}]}, t)
    recusa("efeito sem região", {**base, "efeitos": [{"tipo": "vento"}]}, t)
    recusa("campo com erro de digitação", {**base, "coluna": 100}, t)
    recusa("força fora do limite", {**base, "efeitos": [{"tipo": "vento", "forca": 9, "onde": esq}]}, t)
    recusa("região vazia", {**base, "efeitos": [{"tipo": "vento", "onde": [{"elipse": [150, 150, 5, 5]}]}]}, t)
    recusa("imagem ausente", {"imagem": "nao.png"}, t)
if "--atualizar" in sys.argv:
    ref.write_text(json.dumps(atual, indent=1) + "\n"); print("referência atualizada")
else:
    velho = json.loads(ref.read_text()) if ref.exists() else {}
    for k, v in atual.items():
        ok(f"{k}: quadros iguais à referência", velho.get(k) == v)
print("TUDO OK" if not falhas else f"{falhas} FALHA(S)")
sys.exit(bool(falhas))
