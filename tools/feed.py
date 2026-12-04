"""Gera o feed público do Instagram da Incanto para o site (incantopasticceria.com.br).

Busca os posts mais recentes pela API, baixa a imagem de cada um (capa, no caso de Reels)
e grava docs/feed/incanto.json + docs/feed/incanto/<id>.jpg, servidos pelo GitHub Pages.
Assim as imagens não expiram e o token nunca sai do GitHub.

Variáveis: IG_TOKEN_INCANTO, IG_USER_ID_INCANTO, BASE_URL. O token nunca é impresso.
"""
import json, os, sys, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timezone

TOKEN = (os.environ.get("IG_TOKEN_INCANTO") or "").strip().strip('"').strip("'")
IG = os.environ.get("IG_USER_ID_INCANTO", "").strip()
BASE = os.environ.get("BASE_URL", "").rstrip("/") + "/"
HOST = "https://graph.facebook.com" if TOKEN.startswith("EAA") else "https://graph.instagram.com"
RAIZ = os.path.join(os.path.dirname(__file__), "..", "docs", "feed")
PASTA = os.path.join(RAIZ, "incanto")
MAX = 9


def get(path, **params):
    params["access_token"] = TOKEN
    url = f"{HOST}/{path}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8", "replace").replace(TOKEN, "***")
        sys.exit(f"! erro da API ({e.code}): {corpo[:400]}")


def main():
    if not TOKEN or not IG:
        sys.exit("! faltam IG_TOKEN_INCANTO ou IG_USER_ID_INCANTO")
    dados = get(f"{IG}/media", fields="id,caption,media_type,media_url,thumbnail_url,permalink,timestamp", limit=MAX)
    os.makedirs(PASTA, exist_ok=True)
    posts, manter = [], set()
    for m in dados.get("data", [])[:MAX]:
        src = m.get("thumbnail_url") if m.get("media_type") == "VIDEO" else m.get("media_url")
        if not src:
            continue
        nome = f"{m['id']}.jpg"
        destino = os.path.join(PASTA, nome)
        if not os.path.exists(destino):
            try:
                with urllib.request.urlopen(src, timeout=60) as r, open(destino, "wb") as f:
                    f.write(r.read())
            except Exception as e:
                print(f"! não baixei a imagem do post {m['id']}: {e}")
                continue
        manter.add(nome)
        posts.append({
            "id": m["id"], "type": m.get("media_type"), "caption": (m.get("caption") or "")[:300],
            "permalink": m.get("permalink"), "timestamp": m.get("timestamp"),
            "image": f"{BASE}feed/incanto/{nome}",
        })
    if not posts:
        sys.exit("! a API não devolveu posts; feed mantido como estava")
    for f in os.listdir(PASTA):
        if f not in manter:
            os.remove(os.path.join(PASTA, f))
    saida = {"username": "pasticceriaincanto", "posts": posts}
    caminho = os.path.join(RAIZ, "incanto.json")
    antigo = None
    if os.path.exists(caminho):
        try:
            antigo = json.load(open(caminho))
        except Exception:
            antigo = None
    if antigo and antigo.get("posts") == posts:
        print("feed sem novidades")
        return
    saida["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    json.dump(saida, open(caminho, "w"), ensure_ascii=False, indent=1)
    print(f"feed atualizado com {len(posts)} posts")


if __name__ == "__main__":
    main()
