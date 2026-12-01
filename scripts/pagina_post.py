"""Gera a página (lista de fotos para o Gemini) de um post: python pagina_post.py post-02 saida.html fotos_dir"""
import base64, html, io, json, re, sys
from PIL import Image
post, saida, fotos = sys.argv[1:4]
itens = json.load(open(f"dados/{post}.json", encoding="utf-8"))
cfg = json.load(open(f"dados/{post}-prompts.json", encoding="utf-8"))
BASE = ("Use a foto do produto que anexei. Crie uma foto vertical (9:16) no estilo fotografia de interiores real, "
 "de uma casa brasileira aconchegante e sofisticada: {cena}. Luz natural quente, tons terrosos (bege, terracota, "
 "verde-oliva, madeira clara), leve granulado de filme. O produto deve aparecer EXATAMENTE como na foto: mesma forma, "
 "cor, material e proporção, em destaque mas natural na cena. Sem flores, sem texto, sem logotipo, sem marca d'água, sem pessoas.")
modelo = open("/home/claude/paginas/post-01.html", encoding="utf-8").read()
cabeca = modelo.split("<header>")[0]
script = modelo[modelo.index("<script>{"):]
def thumb(i):
    im = Image.open(f"{fotos}/produto-{i:02d}.jpg").convert("RGB"); w, h = im.size; s = min(w, h)
    im = im.crop(((w-s)//2, (h-s)//2, (w-s)//2+s, (h-s)//2+s)).resize((260, 260)); b = io.BytesIO(); im.save(b, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def brl(v): return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
cards = []
for it in itens:
    i = it["ordem"]; p = BASE.format(cena=cfg["cenas"][str(i)])
    url = f"https://shopee.com.br/product/{it['shopid']}/{it['itemid']}"
    cards.append(f'''<li class="card" id="p{i:02d}"><img src="{thumb(i)}" alt="{html.escape(it['nome'])}">
<div class="info"><div class="top"><span class="num">{i:02d}</span><h3>{html.escape(it['nome'])}</h3><span class="price">{brl(it['preco'])}</span></div>
<p class="file">Anexe <b>produto-{i:02d}.jpg</b> · salve como <b>{i:02d}.png</b> · <a href="{url}" target="_blank" rel="noopener">abrir na Shopee ↗</a></p>
<p class="prompt">{html.escape(p)}</p>
<div class="act"><button class="copy" data-t="{html.escape(p)}">Copiar texto</button><label><input type="checkbox" data-k="{post}-p{i:02d}"> feito</label></div></div></li>''')
corpo = f'''<header><div class="band"><h1>{html.escape(cfg["titulo"])}</h1><p class="lead">{html.escape(cfg["lead"])}</p>
<ol class="steps"><li><b>1. Anexe a foto</b>Está em <b>{post.replace("-", " ").title()} › fotos dos produtos</b>, com o mesmo número do item.</li>
<li><b>2. Gere no Gemini</b>Clique em “Copiar texto”, cole e envie. Se o produto sair diferente, peça para refazer.</li>
<li><b>3. Salve na pasta</b>Use o nome indicado (00.png para a capa, 01.png, 02.png…).</li></ol></div></header>
<section class="band"><div class="capa"><h2>Capa · 00.png</h2><p class="file">Não leva produto: é só o ambiente. Eu escrevo o título por cima.</p>
<p class="prompt">{html.escape(cfg["capa"])}</p><div class="act"><button class="copy" data-t="{html.escape(cfg["capa"])}">Copiar texto</button><label><input type="checkbox" data-k="{post}-capa"> feito</label></div></div></section>
<section class="band" style="padding-top:0"><h2>Produtos</h2><ul class="list">{"".join(cards)}</ul>
<p class="note">Lembrete: ao publicar no TikTok, ative o aviso de conteúdo gerado por IA.</p></section>'''
out = cabeca.replace("<title>Post 01 · cafuné decor</title>", f"<title>{html.escape(cfg['titulo'].split(' · ')[0])} · cafuné decor</title>") + corpo + script
open(saida, "w", encoding="utf-8").write(out); print("ok", len(out))
