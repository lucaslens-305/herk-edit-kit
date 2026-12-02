#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dicas_miami_reel.py: gerador de Reels "DICAS DE MIAMI" (motion graphics + b-roll)
==================================================================================

Gera um Reel vertical informativo (1080x1920, 30 fps, H.264 yuv420p, AAC opcional)
no formato de reel de notícia local: vídeo/foto de fundo com zoom lento, textos
grandes animados (uma ideia por tela), barra superior fixa "DICAS DE MIAMI" e
barra de progresso fina mostrando em qual dica estamos (1/4, 2/4...).

Estrutura fixa do vídeo
-----------------------
  1. GANCHO        frase curta em letras grandes, legível já nos 2 primeiros segundos
  2. DICAS (3 a 4) uma por tela: etiqueta "DICA n", palavra-chave em caixa colorida
                   (entra com "pop" 0,9 -> 1,0) e a frase curta logo abaixo
  3. O QUE FAZER   consequência prática em uma frase
  4. CTA           "Segue @perfil para mais dicas de Miami" (3 s por padrão)

Animações: cada texto entra deslizando de baixo para cima + fade-in (0,4 s) e sai
com fade-out (0,3 s). Números, preços, horários e @perfis são destacados
automaticamente na cor de destaque; o campo "destaque" de cada item também.

Requisitos
----------
  * Python 3.8+
  * Pillow:  pip install pillow
  * FFmpeg e ffprobe no PATH (https://ffmpeg.org; no Mac: brew install ffmpeg)
  * Opcional: fonte Montserrat Bold instalada (Google Fonts, licença OFL).
    Sem ela, o script usa DejaVu Sans Bold e avisa no terminal.

Como rodar
----------
  python3 dicas_miami_reel.py --input exemplo.json --bg ./fundos --output reel.mp4

  # com narração ou música (sai com AAC; o áudio é cortado/completado com
  # silêncio para durar exatamente o mesmo que o vídeo)
  python3 dicas_miami_reel.py --input exemplo.json --bg ./fundos \
      --audio narracao.m4a --output reel.mp4

  # teste rápido: comprime toda a estrutura em 10 s e roda as checagens
  python3 dicas_miami_reel.py --input exemplo.json --bg ./fundos \
      --teste 10 --verificar --output teste_10s.mp4

Flags
-----
  --input            JSON com gancho, dicas, prática e cores (obrigatório)
  --bg               pasta com vídeos/fotos de fundo, usados em ordem alfabética
                     (01.mp4, 02.jpg, ...). Se omitida, usa "fundo" do JSON; se
                     não houver nenhum, gera um degradê "pôr do sol" de reserva.
  --audio            narração ou música (opcional). Sem áudio o MP4 sai mudo.
  --cor-destaque     cor de destaque em hexadecimal (padrão #FF7A1A, laranja Miami)
  --duracao-dica     segundos por dica quando a dica não define "duracao" (padrão 5)
  --output           caminho do .mp4 final (obrigatório)
  --fonte            caminho de uma fonte bold .ttf/.otf (opcional)
  --perfil           @ usado no CTA padrão (padrão @jehhbarbosa)
  --duracao-gancho / --duracao-pratica / --duracao-cta   (padrões 3 / 4 / 3 s)
  --teste N          reescala todas as durações para caber em N segundos
  --verificar        após renderizar: ffprobe, margens de segurança e 3 frames
                     (gancho, dica, CTA) salvos em <output>_verificacao/
  --manter-temp      não apaga a pasta temporária (útil para depurar)

Como montar o JSON de entrada (sempre UTF-8, acentos funcionam: ç, ã, é...)
-----------------------------------------------------------------------------
  {
    "gancho": "4 praias de Miami que quase ninguém conhece",
    "dicas": [
      {"texto": "Crandon Park: estacionamento $7 o dia todo", "destaque": "$7"},
      {"texto": "Bill Baggs: farol histórico e mar calmo", "destaque": "mar calmo"},
      {"texto": "Haulover: tem um trecho oficial de nudismo", "destaque": "Haulover"},
      {"texto": "Oleta River: praia de rio, sem ondas e com caiaque", "destaque": "sem ondas",
       "duracao": 6}
    ],
    "pratica": "Salva esse reel para a sua próxima ida à praia",
    "cor_destaque": "#FF7A1A"
  }

  Campos opcionais:
    "gancho" / "pratica" / "cta"  aceitam texto simples ou objeto
                                  {"texto": ..., "destaque": ..., "duracao": ...}
    "titulo"            sinônimo de "gancho"
    "cta"               padrão: "Segue @jehhbarbosa para mais dicas de Miami"
    "selo"              texto da barra superior (padrão "DICAS DE MIAMI")
    "rotulo_pratica"    etiqueta da tela prática (padrão "O QUE FAZER")
    "cor_caixa"         cor das caixas atrás dos textos (padrão #101014)
    "opacidade_caixa"   0 a 1 (padrão 0.72)
    "cor_texto"         cor do texto principal (padrão #FFFFFF)
    "cor_texto_destaque" cor do texto dentro da caixa de destaque (padrão:
                        automática, preto ou branco, o que tiver mais contraste)
    "escurecimento"     escurecimento geral do fundo, 0 a 1 (padrão 0.12)
    "destacar_numeros"  true/false: realça números e preços automaticamente
    "fundo"             pasta de fundos, relativa ao JSON (a flag --bg tem prioridade)
  "destaque" pode ser uma string ou uma lista de strings.
    "mostrar_destaque"  false esconde a caixa da palavra-chave de uma dica (útil quando
                        um painel já mostra o número, ex.: contador "70 MILHAS")

Motion graphics por tela (opcional, em gancho, dicas e prática)
---------------------------------------------------------------
  Cada item pode ganhar UM destes blocos. Exemplo completo: exemplo_turnpike.json

  "mapa": mapa esquemático animado em tela cheia (o texto desce para a base).
    {"base": "sul_da_florida",          # arquivo em mapas/ (ou caminho de um .json)
     "camadas": [
       {"tipo": "via", "via": "turnpike", "de": "SR-836", "ate": "Southern Blvd",
        "estilo": "fechada|rota|congestionada|bloqueada|destaque",
        "inicio": 0.2, "duracao": 1.5},           # desenha o trecho progressivamente
       {"tipo": "marcador", "lugar": "Doral", "rotulo": "G20 · Doral",
        "icone": "pino|estrela", "lado": "direita|esquerda", "inicio": 0.5},
       {"tipo": "selo", "texto": "Fechada", "via": "turnpike", "posicao": 0.5,
        "dx": -150, "inicio": 1.0},               # carimbo que bate na tela
       {"tipo": "etiqueta", "texto": "70 mi", "via": "turnpike", "posicao": 0.5},
       {"tipo": "escudo", "via": "i95", "inicio": 1.7}   # placa da via saltando
     ]}
    Lugares e vias disponíveis estão em mapas/sul_da_florida.json; "de"/"ate"/"lugar"
    também aceitam [lat, lon]. O mapa é ilustrativo (fora de escala), não navegação.

  "painel": um ou mais cartões animados acima do texto.
    {"tipo": "contador", "valor": 70, "rotulo": "milhas", "prefixo": "$", "casas": 0}
    {"tipo": "calendario", "dia": 14, "mes": "dez", "semana": "segunda"}
    {"tipo": "linha_do_tempo", "de": "17:00", "ate": "02:00",
     "faixas": [{"rotulo": "Norte", "sentido": "norte", "inicio": "17:00",
                 "fim": "21:00", "aprox": true}, ...]}
    {"tipo": "icones", "itens": [{"icone": "relogio|casa|carro|alerta",
                                  "rotulo": "Saia cedo"}, ...]}
  Use uma lista para pôr dois cartões lado a lado: "painel": [{contador}, {calendario}].

Como trocar cores e fonte
-------------------------
  * Cor de destaque: --cor-destaque "#00C2A8" (a flag vence o JSON) ou
    "cor_destaque" no JSON. Aceita #RGB ou #RRGGBB.
  * Caixas: "cor_caixa" e "opacidade_caixa" no JSON.
  * Fonte: --fonte /caminho/Montserrat-ExtraBold.ttf. Sem a flag, o script procura
    Montserrat Bold no sistema (fc-match e pastas de fontes) e, se não achar,
    DejaVu Sans Bold.

Duração e sincronização com narração
------------------------------------
  Duração total = gancho + soma das dicas + prática + CTA (cada uma arredondada
  para frames inteiros de 1/30 s). Para sincronizar com uma narração, cronometre
  cada trecho falado e coloque "duracao" em cada item do JSON. O script mostra a
  linha do tempo e avisa se o áudio for mais curto ou mais longo que o vídeo.

Margens de segurança
--------------------
  Nenhum texto fica a menos de 120 px do topo ou da base (área dos botões do
  Instagram); o script verifica isso em cada elemento, inclusive durante a animação.
  O conteúdo principal fica centralizado acima do meio da tela, longe da legenda.

Determinismo
------------
  Mesmo input + mesmas versões de FFmpeg/Pillow/fonte => MP4 idêntico byte a byte
  (metadados zerados, flags bitexact, threads do encoder fixas). O SHA-256 da saída
  é impresso no fim para conferência.
"""

from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
except ImportError:  # pragma: no cover
    sys.exit("ERRO: Pillow não está instalado. Rode: pip install pillow")

# --------------------------------------------------------------------------- #
# Constantes de formato e layout (pixels no quadro final 1080x1920)
# --------------------------------------------------------------------------- #
W, H, FPS = 1080, 1920, 30
SS = 2                      # supersampling dos textos (antialiasing das caixas)
SAFE_TOP = 120              # margens de segurança exigidas (botões do Instagram)
SAFE_BOTTOM = 120
SAFE_SIDE = 40
SIDE = 90                   # margem lateral do conteúdo
CONTENT_W = W - 2 * SIDE    # 900 px úteis
TOPBAR_Y = 150              # topo da barra "DICAS DE MIAMI"
CONTENT_TOP = 300           # faixa onde ficam os blocos de texto
CONTENT_BOTTOM = 1540
CONTENT_CENTER = 880        # centro óptico (acima do meio, longe da legenda do IG)
PROGRESS_BAR_Y = H - 230    # topo da barra de progresso (fina, 6 px)
PROGRESS_BAR_H = 6

FADE_IN = 12                # frames (0,4 s)
FADE_OUT = 9                # frames (0,3 s)
POP_FRAMES = 9              # frames do pop da palavra-chave (0,3 s)
CHIP_FADE_IN = 8
SLIDE_PX = 48               # deslize de baixo para cima
STAGGER = (0, 4, 8)         # atraso (frames) de etiqueta, palavra-chave e frase
ZOOM_END = 1.05             # zoom lento do fundo: 1,00 -> 1,05
IMG_WORK = (2160, 3840)     # resolução de trabalho do zoom (reduz tremido)
VID_WORK = (1620, 2880)

DEFAULT_DUR = {"gancho": 3.0, "dica": 5.0, "pratica": 4.0, "cta": 3.0}
DEFAULT_ACCENT = "#FF7A1A"
DEFAULT_BOX = "#101014"
DEFAULT_BOX_ALPHA = 0.72
DEFAULT_HANDLE = "@jehhbarbosa"
DEFAULT_SEAL = "DICAS DE MIAMI"
DEFAULT_PRACTICE_LABEL = "O QUE FAZER"

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
VID_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi"}

# números, preços, horários, porcentagens e códigos de via/evento, sempre inteiros:
# "$7", "US$ 12", "4h", "10am", "30%", "I-95", "US-441", "SR-836", "G20"
NUM_RE = re.compile(
    r"(?<![\w$])(?:US\$\s?|\$\s?)?(?:[A-Za-z]{1,3}-?)?\d(?:[\d.,:h]*\d)?"
    r"(?:\s?(?:%|h|am|pm|min|km|mi|°F|°C))?(?!\w)"
)
HANDLE_RE = re.compile(r"@[\w.]+\w")


class ReelError(Exception):
    """Erro de uso/entrada com mensagem amigável."""


def log(msg: str = "") -> None:
    print(msg, flush=True)


# --------------------------------------------------------------------------- #
# Cores
# --------------------------------------------------------------------------- #
def hex_to_rgb(value: str, campo: str) -> tuple:
    s = str(value).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        raise ReelError(f'Cor inválida em {campo}: "{value}". Use hexadecimal, ex.: #FF7A1A')
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def _lum(rgb) -> float:
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def best_text_on(bg) -> tuple:
    dark, light = (17, 17, 17), (255, 255, 255)
    return dark if contrast(bg, dark) >= contrast(bg, light) else light


# --------------------------------------------------------------------------- #
# Fontes
# --------------------------------------------------------------------------- #
FONT_DIRS = [
    "/usr/share/fonts", "/usr/local/share/fonts", "~/.fonts", "~/.local/share/fonts",
    "/Library/Fonts", "~/Library/Fonts", "/System/Library/Fonts", "C:/Windows/Fonts",
]
MONTSERRAT_NAMES = [
    "montserrat-bold.ttf", "montserrat-bold.otf", "montserrat bold.ttf",
    "montserrat[wght].ttf", "montserrat-variablefont_wght.ttf",
]
DEJAVU_NAMES = ["dejavusans-bold.ttf"]


def _font_index() -> dict:
    found = {}
    for d in FONT_DIRS:
        p = Path(d).expanduser()
        if not p.is_dir():
            continue
        try:
            files = sorted(p.rglob("*"))
        except OSError:
            continue
        for f in files:
            if f.suffix.lower() in (".ttf", ".otf") and f.name.lower() not in found:
                found[f.name.lower()] = f
    return found


def find_font(user_path):
    """Devolve (caminho, nome legível). Prioridade: --fonte > Montserrat > DejaVu."""
    if user_path:
        p = Path(user_path).expanduser()
        if not p.is_file():
            raise ReelError(f"Fonte não encontrada: {p}")
        return str(p), p.name
    if shutil.which("fc-match"):
        r = subprocess.run(["fc-match", "-f", "%{file}", "Montserrat:style=Bold"],
                           capture_output=True, text=True)
        if r.returncode == 0 and "montserrat" in r.stdout.lower() and Path(r.stdout).is_file():
            return r.stdout, Path(r.stdout).name
    idx = _font_index()
    for n in MONTSERRAT_NAMES:
        if n in idx:
            return str(idx[n]), idx[n].name
    for n in DEJAVU_NAMES:
        if n in idx:
            log("Aviso: Montserrat Bold não encontrada; usando DejaVu Sans Bold. "
                "Instale a Montserrat ou use --fonte.")
            return str(idx[n]), idx[n].name
    try:  # matplotlib traz a DejaVu Sans Bold
        import matplotlib  # type: ignore
        p = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans-Bold.ttf"
        if p.is_file():
            log("Aviso: usando DejaVu Sans Bold do matplotlib.")
            return str(p), p.name
    except ImportError:
        pass
    raise ReelError("Nenhuma fonte bold encontrada. Instale Montserrat ou DejaVu Sans, "
                    "ou passe --fonte /caminho/fonte.ttf")


class FontBank:
    def __init__(self, path: str):
        self.path = path
        self.cache = {}

    def get(self, px: float):
        size = max(8, int(round(px * SS)))
        if size not in self.cache:
            f = ImageFont.truetype(self.path, size)
            try:  # fonte variável (ex.: Montserrat[wght].ttf): força Bold
                names = [n.decode() if isinstance(n, bytes) else n
                         for n in f.get_variation_names()]
                if "Bold" in names:
                    f.set_variation_by_name("Bold")
            except (OSError, AttributeError, ValueError):
                pass
            self.cache[size] = f
        return self.cache[size]


# --------------------------------------------------------------------------- #
# Texto rico: destaques, quebra de linha equilibrada e renderização
# --------------------------------------------------------------------------- #
def highlight_mask(text: str, destaques, numbers: bool) -> list:
    mask = [False] * len(text)
    low = text.lower()
    if isinstance(destaques, str):
        destaques = [destaques]
    for d in destaques or []:
        d = str(d).strip()
        if not d:
            continue
        start = 0
        while True:
            i = low.find(d.lower(), start)
            if i < 0:
                break
            for j in range(i, i + len(d)):
                mask[j] = True
            start = i + len(d)
    patterns = [HANDLE_RE] + ([NUM_RE] if numbers else [])
    for rx in patterns:
        for m in rx.finditer(text):
            for j in range(m.start(), m.end()):
                mask[j] = True
    return mask


def rich_words(text: str, mask: list) -> list:
    words = []
    for m in re.finditer(r"\S+", text):
        runs = []
        for j in range(m.start(), m.end()):
            if runs and runs[-1][1] == mask[j]:
                runs[-1][0] += text[j]
            else:
                runs.append([text[j], mask[j]])
        words.append([(s, f) for s, f in runs])
    return words


def _word_w(font, word) -> float:
    return sum(font.getlength(s) for s, _ in word)


def _greedy(widths, space, maxw):
    lines, cur, cw = [], [], 0.0
    for i, ww in enumerate(widths):
        if not cur:
            cur, cw = [i], ww
        elif cw + space + ww <= maxw:
            cur.append(i)
            cw += space + ww
        else:
            lines.append(cur)
            cur, cw = [i], ww
    if cur:
        lines.append(cur)
    return lines


def wrap_balanced(words, font, maxw):
    """Quebra gulosa e depois equilibra as linhas (visual editorial, sem 'viúvas')."""
    widths = [_word_w(font, w) for w in words]
    if not widths or max(widths) > maxw:
        return None
    space = font.getlength(" ")
    n = len(_greedy(widths, space, maxw))
    lo, hi = max(widths), maxw
    for _ in range(24):
        mid = (lo + hi) / 2
        if len(_greedy(widths, space, mid)) <= n:
            hi = mid
        else:
            lo = mid
    return [[words[i] for i in line] for line in _greedy(widths, space, hi)]


def _ink_extents(font):
    top = -font.getbbox("ÁÉÍÓÚÃÇHÂ", anchor="ls")[1]
    bot = font.getbbox("gjpqyçÇ", anchor="ls")[3]
    return top, bot


def _even(v: float) -> int:
    v = int(math.ceil(v))
    return v + (-v % SS)


def to1x(img):
    return img.resize((img.width // SS, img.height // SS), Image.LANCZOS)


def render_block(text, mask, fonts, px_max, px_min, max_lines, max_w, *,
                 text_rgb, hi_rgb, box_rgba, padx, pady, gap, radius, one_line_min=None):
    """Bloco de texto com uma caixa arredondada por linha. Devolve imagem em SS.

    one_line_min: se definido, tenta primeiro caber em UMA linha reduzindo a fonte
    até esse tamanho; só depois aceita quebrar (usado na palavra-chave).
    """
    words = rich_words(text, mask)
    if not words:
        raise ReelError("Texto vazio no JSON.")
    attempts = []
    if one_line_min:
        attempts.append((1, range(int(px_max), int(one_line_min) - 1, -2)))
    attempts.append((max_lines, range(int(px_max), int(px_min) - 1, -2)))
    chosen = None
    for limit, sizes in attempts:
        for px in sizes:
            f = fonts.get(px)
            lines = wrap_balanced(words, f, (max_w - 2 * padx) * SS)
            if lines and len(lines) <= limit:
                chosen = (f, lines)
                break
        if chosen:
            break
    if chosen is None:
        raise ReelError(f'Texto longo demais para caber na tela: "{text}". '
                        "Encurte para uma ideia por tela.")
    f, lines = chosen
    space = f.getlength(" ")
    top, bot = _ink_extents(f)
    px_, py_, gap_ = padx * SS, pady * SS, gap * SS
    widths = [sum(_word_w(f, w) for w in ln) + space * (len(ln) - 1) for ln in lines]
    bws = [w + 2 * px_ for w in widths]
    bh = top + bot + 2 * py_
    iw = _even(max(bws))
    ih = _even(len(lines) * bh + (len(lines) - 1) * gap_)
    img = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        y0 = i * (bh + gap_)
        x0 = (iw - bws[i]) / 2
        if box_rgba[3] > 0:
            d.rounded_rectangle([x0, y0, x0 + bws[i], y0 + bh], radius=radius * SS,
                                fill=box_rgba)
        x, base = x0 + px_, y0 + py_ + top
        for wi, word in enumerate(ln):
            if wi:
                x += space
            for s, flag in word:
                d.text((x, base), s, font=f, fill=(hi_rgb if flag else text_rgb) + (255,),
                       anchor="ls")
                x += f.getlength(s)
    return img


def _tracked_len(font, text, tracking):
    return sum(font.getlength(c) for c in text) + tracking * max(0, len(text) - 1)


def render_tag(text, fonts, px, *, tracking, text_rgb, box_rgba, padx, pady, radius,
               dot_rgb=None):
    """Etiqueta/pílula de uma linha com espaçamento entre letras. Devolve imagem em SS."""
    f = fonts.get(px)
    tr = tracking * SS
    top, bot = _ink_extents(f)
    tw = _tracked_len(f, text, tr)
    dot_d = (px * 0.42) * SS if dot_rgb else 0
    dot_gap = (px * 0.5) * SS if dot_rgb else 0
    iw = _even(tw + dot_d + dot_gap + 2 * padx * SS)
    ih = _even(top + bot + 2 * pady * SS)
    img = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, iw - 1, ih - 1], radius=radius * SS, fill=box_rgba)
    x = padx * SS
    base = pady * SS + top
    if dot_rgb:
        cy = base - top / 2 + bot / 4
        d.ellipse([x, cy - dot_d / 2, x + dot_d, cy + dot_d / 2], fill=dot_rgb + (255,))
        x += dot_d + dot_gap
    for c in text:
        d.text((x, base), c, font=f, fill=text_rgb + (255,), anchor="ls")
        x += f.getlength(c) + tr
    return img


# --------------------------------------------------------------------------- #
# Estrutura do roteiro
# --------------------------------------------------------------------------- #
@dataclass
class Scene:
    kind: str          # gancho | dica | pratica | cta
    item: dict
    index: int         # número da dica (1..N) ou 0
    start: int = 0     # frame inicial
    frames: int = 0


@dataclass
class Element:
    name: str
    path: str          # PNG estático ou padrão de sequência (pop)
    x: int
    y: int
    w: int
    h: int
    start: int         # frame em que entra
    frames: int        # quantos frames fica na tela
    fade_out: bool
    kind: str          # static | pop (palavra-chave) | seq (painel animado)
    ink: tuple         # (left, top, right, bottom) da tinta visível, relativo a x,y


def as_item(value, campo):
    if value is None:
        return None
    if isinstance(value, str):
        return {"texto": value}
    if isinstance(value, dict) and isinstance(value.get("texto"), str):
        return dict(value)
    raise ReelError(f'"{campo}" deve ser um texto ou um objeto com "texto".')


def load_input(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise ReelError(f"Arquivo JSON não encontrado: {path}")
    except json.JSONDecodeError as e:
        raise ReelError(f"JSON inválido em {path}: linha {e.lineno}, coluna {e.colno}: {e.msg}")


def build_scenes(data: dict, args) -> list:
    gancho = as_item(data.get("gancho", data.get("titulo")), "gancho")
    if not gancho or not gancho["texto"].strip():
        raise ReelError('O JSON precisa de "gancho" (ou "titulo").')
    dicas_raw = data.get("dicas")
    if not isinstance(dicas_raw, list) or not dicas_raw:
        raise ReelError('O JSON precisa de "dicas": uma lista com 3 a 4 itens.')
    dicas = [as_item(d, f"dicas[{i}]") for i, d in enumerate(dicas_raw)]
    if not 3 <= len(dicas) <= 4:
        log(f"Aviso: o formato pede 3 a 4 dicas; o JSON tem {len(dicas)}.")
    pratica = as_item(data.get("pratica"), "pratica")
    if not pratica or not pratica["texto"].strip():
        raise ReelError('O JSON precisa de "pratica" (o que fazer, em uma frase).')
    handle = args.perfil or DEFAULT_HANDLE
    if not handle.startswith("@"):
        handle = "@" + handle
    cta = as_item(data.get("cta"), "cta") or {"texto": f"Segue {handle} para mais dicas de Miami"}

    def dur(item, flag_value, default):
        v = item.get("duracao")
        if v is None:
            v = flag_value if flag_value is not None else default
        try:
            v = float(v)
        except (TypeError, ValueError):
            raise ReelError(f'"duracao" inválida: {v!r}')
        if v <= 0:
            raise ReelError(f'"duracao" deve ser positiva: {v}')
        return v

    scenes = [Scene("gancho", gancho, 0)]
    durs = [dur(gancho, args.duracao_gancho, DEFAULT_DUR["gancho"])]
    for i, d in enumerate(dicas, 1):
        scenes.append(Scene("dica", d, i))
        durs.append(dur(d, args.duracao_dica, DEFAULT_DUR["dica"]))
    scenes.append(Scene("pratica", pratica, 0))
    durs.append(dur(pratica, args.duracao_pratica, DEFAULT_DUR["pratica"]))
    scenes.append(Scene("cta", cta, 0))
    durs.append(dur(cta, args.duracao_cta, DEFAULT_DUR["cta"]))

    if args.teste:
        k = args.teste / sum(durs)
        durs = [d * k for d in durs]
    frames = [max(1, int(round(d * FPS))) for d in durs]
    if args.teste:  # fecha a conta exatamente em N segundos
        frames[-1] += int(round(args.teste * FPS)) - sum(frames)
    min_f = STAGGER[-1] + FADE_IN + FADE_OUT + 1
    t = 0
    for sc, nf in zip(scenes, frames):
        if nf < min_f:
            raise ReelError(f"Tela '{sc.kind}' curta demais ({nf / FPS:.2f}s). "
                            f"Mínimo {min_f / FPS:.2f}s para as animações.")
        sc.start, sc.frames = t, nf
        t += nf

    if not args.teste:
        for sc in scenes:
            if sc.kind == "dica" and not 4.0 <= sc.frames / FPS <= 6.0:
                log(f"Aviso: dica {sc.index} dura {sc.frames / FPS:.1f}s "
                    "(o formato pede 4 a 6 s).")
        total = t / FPS
        if not 30.0 <= total <= 45.0:
            log(f"Aviso: duração total {total:.1f}s (o formato pede 30 a 45 s). "
                "Ajuste --duracao-dica ou 'duracao' de cada item.")
    for sc in scenes:
        n = len(sc.item["texto"].split())
        if sc.kind == "gancho" and n > 12:
            log(f"Aviso: gancho com {n} palavras; difícil ler em 2 s. Tente 6 a 10.")
        if sc.kind == "dica" and n > 14:
            log(f"Aviso: dica {sc.index} tem {n} palavras. Uma ideia por tela.")
    return scenes


# --------------------------------------------------------------------------- #
# Gráficos (Pillow)
# --------------------------------------------------------------------------- #
@dataclass
class Style:
    accent: tuple
    accent_text: tuple
    box: tuple
    box_alpha: float
    text: tuple
    darken: float
    numbers: bool

    @property
    def box_rgba(self):
        return self.box + (int(round(self.box_alpha * 255)),)


def ease_out_back(p: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def save_png(img, path: Path):
    img.save(path, format="PNG", compress_level=1)


def make_chrome(style: Style, fonts: FontBank, seal: str, path: Path):
    """Camada fixa: escurecimento, degradês (base e topo) e barra 'DICAS DE MIAMI'."""
    col = Image.new("L", (1, H))
    for y in range(H):
        v = y / (H - 1)
        bottom = 0.0 if v < 0.45 else 0.72 * ((v - 0.45) / 0.55) ** 1.6
        top = 0.0 if v > 0.16 else 0.45 * (1 - v / 0.16) ** 2
        a = 1 - (1 - style.darken) * (1 - bottom) * (1 - top)
        col.putpixel((0, y), int(round(a * 255)))
    chrome = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    chrome.putalpha(col.resize((W, H), Image.NEAREST))
    bar = to1x(render_tag(seal.upper(), fonts, 32, tracking=6, text_rgb=(255, 255, 255),
                          box_rgba=style.box + (int(255 * 0.85),), padx=30, pady=20,
                          radius=40, dot_rgb=style.accent))
    bx = (W - bar.width) // 2
    chrome.alpha_composite(bar, (bx, TOPBAR_Y))
    save_png(chrome, path)
    return (bx, TOPBAR_Y, bx + bar.width, TOPBAR_Y + bar.height)


def make_progress(scenes, style: Style, fonts: FontBank, outdir: Path):
    """Sequência PNG da barra de progresso segmentada (uma imagem por frame)."""
    tips = [s for s in scenes if s.kind == "dica"]
    n = len(tips)
    total = sum(s.frames for s in scenes)
    gap = 10
    seg_w = (CONTENT_W - gap * (n - 1)) / n
    f = fonts.get(26)
    top, bot = _ink_extents(f)
    label_h = (top + bot) / SS
    lw, lh = CONTENT_W, int(math.ceil(label_h + 12 + PROGRESS_BAR_H))
    lh += lh % 2
    bar_y = lh - PROGRESS_BAR_H
    outdir.mkdir(parents=True)
    cache = {}
    for fr in range(total):
        fills, label = [], ""
        for i, s in enumerate(tips):
            p = (fr - s.start + 1) / s.frames
            fills.append(int(round(seg_w * SS * min(1.0, max(0.0, p)))))
            if s.start <= fr < s.start + s.frames:
                label = f"{i + 1}/{n}"
        key = (tuple(fills), label)
        if key not in cache:
            img = Image.new("RGBA", (lw * SS, lh * SS), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            r = PROGRESS_BAR_H * SS / 2
            for i in range(n):
                x0 = i * (seg_w + gap) * SS
                y0, y1 = bar_y * SS, (bar_y + PROGRESS_BAR_H) * SS - 1
                d.rounded_rectangle([x0, y0, x0 + seg_w * SS - 1, y1], radius=r,
                                    fill=(255, 255, 255, 72))
                if fills[i] >= 2:
                    d.rounded_rectangle([x0, y0, x0 + fills[i] - 1, y1], radius=r,
                                        fill=style.accent + (255,))
            if label:
                tr = 3 * SS
                x = lw * SS - _tracked_len(f, label, tr)
                for c in label:
                    d.text((x, top), c, font=f, fill=(255, 255, 255, 235), anchor="ls")
                    x += f.getlength(c) + tr
            buf = outdir / f"_cache_{len(cache):04d}.png"
            save_png(to1x(img), buf)
            cache[key] = buf.read_bytes()
            buf.unlink()
        (outdir / f"{fr:05d}.png").write_bytes(cache[key])
    y = PROGRESS_BAR_Y - bar_y
    return str(outdir / "%05d.png"), (SIDE, y, SIDE + lw, y + lh), total


def stack_group(imgs, gaps, mode="center", anchor=None):
    """Posiciona um grupo de imagens na vertical; devolve lista de (x, y).

    mode: "center" (centro óptico), "top" (começa em anchor) ou "bottom" (termina em anchor).
    """
    total = sum(i.height for i in imgs) + sum(gaps)
    if mode == "top":
        y = int(anchor)
    elif mode == "bottom":
        y = int(anchor - total)
    else:
        y = max(CONTENT_TOP, int(round(CONTENT_CENTER - total / 2)))
    if y < TOPBAR_Y + 100 or y + total > CONTENT_BOTTOM:
        raise ReelError("Bloco de texto alto demais para a área segura. Encurte o texto "
                        "(uma ideia por tela).")
    pos = []
    for i, img in enumerate(imgs):
        pos.append(((W - img.width) // 2, y))
        y += img.height + (gaps[i] if i < len(gaps) else 0)
    return pos


def write_pop_frames(master_ss, outdir: Path, stem: str):
    """Pop da palavra-chave: escala 0,9 -> 1,0 (easeOutBack suave) em POP_FRAMES."""
    w, h = master_ss.width // SS, master_ss.height // SS
    pw, ph = int(math.ceil(w * 0.03)) + 2, int(math.ceil(h * 0.03)) + 2
    cw, ch = w + 2 * pw, h + 2 * ph
    for k in range(POP_FRAMES):
        p = k / (POP_FRAMES - 1)
        s = 0.9 + 0.1 * ease_out_back(p) if k < POP_FRAMES - 1 else 1.0
        sw, sh = max(1, int(round(w * s))), max(1, int(round(h * s)))
        frame = master_ss.resize((sw, sh), Image.LANCZOS)
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        canvas.paste(frame, ((cw - sw) // 2, (ch - sh) // 2))
        save_png(canvas, outdir / f"{stem}_{k:02d}.png")
    return str(outdir / f"{stem}_%02d.png"), pw, ph, cw, ch


# --------------------------------------------------------------------------- #
# Motion graphics: mapas e painéis animados (sequências PNG geradas pelo Pillow)
# --------------------------------------------------------------------------- #
MAP_DIR = Path(__file__).resolve().parent / "mapas"
DYN_Y0, DYN_Y1 = 200, 1100      # faixa animada do mapa (pinos, rotas, selos)
PANEL_Y = 290                   # topo do painel de gráficos
PANEL_GAP = 36                  # espaço entre painel e texto
MAP_TEXT_BOTTOM = 1520          # base do bloco de texto nas telas com mapa
MAP_FOCUS_BOTTOM = 930          # abaixo disso o texto começa a cobrir o mapa
CYCLE = 30                      # período (frames) das animações em loop
CARD_ALPHA = 0.86
RED = (255, 59, 48)
AMBER = (255, 159, 10)
GOLD = (255, 214, 10)
WATER = (9, 20, 34)
LAND = (24, 36, 52)
COAST = (72, 112, 150)
ROAD = (96, 112, 134)
ROAD_CASE = (12, 20, 30)
LABEL = (176, 190, 210)


def clamp01(v):
    return 0.0 if v < 0 else 1.0 if v > 1 else v


def prog(t, t0, d):
    if d <= 0:
        return 1.0 if t >= t0 else 0.0
    return clamp01((t - t0) / d)


def ease_out_cubic(p):
    return 1 - (1 - clamp01(p)) ** 3


def ease_in_out(p):
    p = clamp01(p)
    return p * p * (3 - 2 * p)


def mix(a, b, k):
    return tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))


def loop_key(f, settle):
    """Depois que as entradas terminam, só sobram loops de 30 frames: reaproveita."""
    return f if f < settle else settle + (f - settle) % CYCLE


def composite(canvas, layer, xy, alpha=1.0):
    """alpha_composite com opacidade extra e recorte nas bordas."""
    if alpha <= 0:
        return
    x, y = int(round(xy[0])), int(round(xy[1]))
    sx, sy = max(0, -x), max(0, -y)
    w = min(layer.width - sx, canvas.width - x - sx)
    h = min(layer.height - sy, canvas.height - y - sy)
    if w <= 0 or h <= 0:
        return
    if (sx, sy, w, h) != (0, 0, layer.width, layer.height):
        layer = layer.crop((sx, sy, sx + w, sy + h))
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v, k=alpha: int(v * k)))
    canvas.alpha_composite(layer, (x + sx, y + sy))


def draw_text_tracked(d, x, y_mid, text, font, fill, tracking=0.0, align="center"):
    """Texto com espaçamento entre letras; coordenadas em pixels SS, y = meio da tinta."""
    top, bot = _ink_extents(font)
    tw = _tracked_len(font, text, tracking)
    if align == "center":
        x -= tw / 2
    elif align == "right":
        x -= tw
    base = y_mid + (top - bot) / 2
    for c in text:
        d.text((x, base), c, font=font, fill=fill, anchor="ls")
        x += font.getlength(c) + tracking
    return tw


def draw_polyline(d, pts, color, width):
    if len(pts) < 2:
        return
    d.line(pts, fill=color, width=max(1, int(round(width))), joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def draw_arrow(d, cx, cy, size, up, fill):
    s = size / 2
    sign = -1 if up else 1
    tip = cy + sign * s
    d.polygon([(cx, tip), (cx - s * 0.9, tip - sign * s * 0.95), (cx + s * 0.9, tip - sign * s * 0.95)],
              fill=fill)
    d.rectangle([cx - s * 0.3, cy - sign * s * 0.1 - (s if not up else 0),
                 cx + s * 0.3, cy - sign * s * 0.1 + (s if up else 0)], fill=fill)


def star_points(cx, cy, r_out, r_in, n=5):
    pts = []
    for k in range(n * 2):
        r = r_out if k % 2 == 0 else r_in
        a = -math.pi / 2 + k * math.pi / n
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


class Poly:
    """Polilinha com parametrização por comprimento (desenhar rota, setas, tracejado)."""

    def __init__(self, pts):
        self.pts = [tuple(p) for p in pts]
        self.cum = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.cum.append(self.cum[-1] + math.dist(a, b))
        self.length = self.cum[-1]

    def at(self, s):
        if len(self.pts) == 1:
            return self.pts[0], (0.0, -1.0)
        s = min(max(s, 0.0), self.length)
        i = min(bisect.bisect_right(self.cum, s) - 1, len(self.pts) - 2)
        a, b = self.pts[i], self.pts[i + 1]
        seg = (self.cum[i + 1] - self.cum[i]) or 1e-9
        u = (s - self.cum[i]) / seg
        return ((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u),
                ((b[0] - a[0]) / seg, (b[1] - a[1]) / seg))

    def sub(self, s0, s1):
        s0, s1 = max(0.0, s0), min(self.length, s1)
        if s1 <= s0:
            return []
        return ([self.at(s0)[0]] + [p for p, c in zip(self.pts, self.cum) if s0 < c < s1]
                + [self.at(s1)[0]])

    def project(self, q):
        best, best_s = None, 0.0
        for i, (a, b) in enumerate(zip(self.pts, self.pts[1:])):
            dx, dy = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dy * dy or 1e-9
            u = clamp01(((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / l2)
            d = math.dist(q, (a[0] + dx * u, a[1] + dy * u))
            if best is None or d < best:
                best, best_s = d, self.cum[i] + u * math.sqrt(l2)
        return best_s


def dashes(poly, dash, gap, offset):
    period = dash + gap
    s = (offset % period) - period
    out = []
    while s < poly.length:
        a, b = max(0.0, s), min(poly.length, s + dash)
        if b - a > 0.5:
            out.append(poly.sub(a, b))
        s += period
    return out


class MapData:
    """Mapa esquemático (JSON em mapas/): projeção, terra, vias, lugares."""

    def __init__(self, path: Path):
        try:
            self.data = json.loads(path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as e:
            raise ReelError(f"Mapa inválido em {path}: linha {e.lineno}: {e.msg}")
        p = self.data["projecao"]
        self.lat0, self.y0, self.ky = p["lat_ref"], p["y_ref"], p["ky"]
        self.lon0, self.x0 = p["lon_ref"], p["x_ref"]
        self.kx = self.ky * math.cos(math.radians(self.lat0)) * p.get("exagero_x", 1.0)
        self.places = {k.lower(): v for k, v in self.data.get("lugares", {}).items()}
        self.roads = self.data.get("vias", {})

    def xy(self, lat, lon):
        return (self.x0 + (lon - self.lon0) * self.kx, self.y0 - (lat - self.lat0) * self.ky)

    def coord(self, ref):
        if isinstance(ref, (list, tuple)) and len(ref) == 2:
            return float(ref[0]), float(ref[1])
        key = str(ref).lower()
        if key not in self.places:
            raise ReelError(f'Lugar "{ref}" não existe no mapa. Opções: '
                            + ", ".join(self.data.get("lugares", {})) + " (ou [lat, lon]).")
        return tuple(self.places[key])

    def road_poly(self, rid, de=None, ate=None) -> Poly:
        if rid not in self.roads:
            raise ReelError(f'Via "{rid}" não existe no mapa. Opções: {", ".join(self.roads)}.')
        poly = Poly([self.xy(*p) for p in self.roads[rid]["pontos"]])
        if de is None and ate is None:
            return poly
        s0 = poly.project(self.xy(*self.coord(de))) if de is not None else 0.0
        s1 = poly.project(self.xy(*self.coord(ate))) if ate is not None else poly.length
        if abs(s1 - s0) < 2:
            raise ReelError(f'Trecho vazio na via "{rid}" entre "{de}" e "{ate}".')
        return Poly(poly.sub(s0, s1)) if s0 < s1 else Poly(poly.sub(s1, s0)[::-1])


def load_map(name, json_dir: Path) -> MapData:
    name = str(name)
    for cand in (Path(name).expanduser(), json_dir / name, json_dir / f"{name}.json",
                 MAP_DIR / name, MAP_DIR / f"{name}.json"):
        if cand.is_file():
            return MapData(cand)
    raise ReelError(f'Mapa base "{name}" não encontrado (procurei ao lado do JSON e em {MAP_DIR}).')


def _coast_x(md: MapData, lat):
    y = md.xy(lat, md.lon0)[1]
    pts = [md.xy(*p) for p in md.data["terra"][0]]
    best = None
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if y1 != y2 and (y1 - y) * (y2 - y) <= 0:
            x = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
            best = x if best is None else max(best, x)
    return min(W, best if best is not None else W)


def shield_tile(fonts, spec, scale=1.0):
    """Placa da via (I-95, US-441, TURNPIKE) em pixels SS."""
    f = fonts.get(20 * scale)
    text = str(spec["texto"])
    tr = 1.5 * SS * scale
    top, bot = _ink_extents(f)
    w = _tracked_len(f, text, tr) + 22 * SS * scale
    h = top + bot + 16 * SS * scale
    img = Image.new("RGBA", (int(math.ceil(w)) + 2, int(math.ceil(h)) + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = hex_to_rgb(spec.get("cor", "#444444"), "escudo.cor")
    tcol = hex_to_rgb(spec.get("texto_cor", "#FFFFFF"), "escudo.texto_cor")
    border = (255, 255, 255) if _lum(col) < 0.4 else (17, 17, 17)
    b = 2.5 * SS * scale
    d.rounded_rectangle([0, 0, w, h], radius=8 * SS * scale, fill=border + (255,))
    d.rounded_rectangle([b, b, w - b, h - b], radius=6 * SS * scale, fill=col + (255,))
    draw_text_tracked(d, w / 2, h / 2, text, f, tcol + (255,), tr)
    return img


def render_base_map(md: MapData, fonts: FontBank, path: Path):
    """Mapa base estático (água, terra, divisas, vias, cidades, placas)."""
    s = SS
    img = Image.new("RGB", (W * s, H * s), WATER)
    d = ImageDraw.Draw(img, "RGBA")
    for poly in md.data["terra"]:
        pts = [(x * s, y * s) for x, y in (md.xy(*p) for p in poly)]
        d.polygon(pts, fill=LAND)
        d.line(pts + [pts[0]], fill=COAST + (170,), width=2 * s, joint="curve")
    for g in range(0, W + 1, 60):
        d.line([(g * s, 0), (g * s, H * s)], fill=(255, 255, 255, 7), width=s)
    for g in range(0, H + 1, 60):
        d.line([(0, g * s), (W * s, g * s)], fill=(255, 255, 255, 7), width=s)
    f_reg = fonts.get(18)
    for dv in md.data.get("divisas", []):
        y = md.xy(dv["lat"], md.lon0)[1]
        xc, x = _coast_x(md, dv["lat"]), 0.0
        while x < xc:
            d.line([(x * s, y * s), (min(x + 14, xc) * s, y * s)], fill=(255, 255, 255, 60),
                   width=2 * s)
            x += 24
        if dv.get("acima"):
            draw_text_tracked(d, 60 * s, (y - 20) * s, dv["acima"], f_reg, (255, 255, 255, 95),
                              4 * s, "left")
        if dv.get("abaixo"):
            draw_text_tracked(d, 60 * s, (y + 22) * s, dv["abaixo"], f_reg, (255, 255, 255, 95),
                              4 * s, "left")
    ordered = sorted(md.roads.items(), key=lambda kv: kv[1].get("classe") == "principal")
    for _, r in ordered:
        pts = [(x * s, y * s) for x, y in (md.xy(*p) for p in r["pontos"])]
        main = r.get("classe") == "principal"
        wd = 5 if main else 3
        d.line(pts, fill=ROAD_CASE + (255,), width=(wd + 4) * s, joint="curve")
        d.line(pts, fill=(ROAD if main else mix(ROAD, LAND, 0.35)) + (255,), width=wd * s,
               joint="curve")
    f_city = fonts.get(21)
    for name in md.data.get("cidades", []):
        x, y = md.xy(*md.coord(name))
        d.ellipse([(x - 5) * s, (y - 5) * s, (x + 5) * s, (y + 5) * s], fill=(235, 240, 248, 255),
                  outline=ROAD_CASE + (255,), width=2 * s)
        draw_text_tracked(d, (x + 13) * s, y * s, name.upper(), f_city, LABEL + (255,), 1.5 * s,
                          "left")
    for rid, r in md.roads.items():
        e = r.get("escudo")
        if not e:
            continue
        poly = md.road_poly(rid)
        (px, py), _ = poly.at(poly.length * float(e.get("posicao", 0.5)))
        t = shield_tile(fonts, e)
        cx, cy = (px + e.get("dx", 0)) * s, (py + e.get("dy", 0)) * s
        img.paste(t, (int(cx - t.width / 2), int(cy - t.height / 2)), t)
    for rl in md.data.get("rotulos", []):
        f = fonts.get(22)
        text = str(rl["texto"])
        top, bot = _ink_extents(f)
        t = Image.new("RGBA", (int(_tracked_len(f, text, 8 * s)) + 4, int(top + bot) + 4),
                      (0, 0, 0, 0))
        draw_text_tracked(ImageDraw.Draw(t), t.width / 2, t.height / 2, text, f,
                          (120, 160, 200, 150), 8 * s)
        t = t.rotate(rl.get("rotacao", 0), expand=True, resample=Image.BICUBIC)
        x, y = md.xy(rl["lat"], rl["lon"])
        img.paste(t, (int(x * s - t.width / 2), int(y * s - t.height / 2)), t)
    if md.data.get("aviso"):
        draw_text_tracked(d, SIDE * s, 262 * s, str(md.data["aviso"]), fonts.get(16),
                          (255, 255, 255, 125), 2 * s, "left")
    img.resize((W, H), Image.LANCZOS).save(path, format="PNG", compress_level=1)


def _dyn(pt):
    """Coordenada do quadro (1x) -> pixel SS dentro da faixa animada do mapa."""
    return (pt[0] * SS, (pt[1] - DYN_Y0) * SS)


def anchor_point(spec, md: MapData, default_pos=0.5):
    if spec.get("via"):
        poly = md.road_poly(spec["via"], spec.get("de"), spec.get("ate"))
        (x, y), _ = poly.at(poly.length * float(spec.get("posicao", default_pos)))
    elif spec.get("lugar") is not None:
        x, y = md.xy(*md.coord(spec["lugar"]))
    else:
        raise ReelError('Camada de mapa precisa de "via" ou "lugar".')
    return x + float(spec.get("dx", 0)), y + float(spec.get("dy", 0))


class ViaLayer:
    """Trecho de via desenhado progressivamente, com estilo de trânsito."""
    STYLES = ("fechada", "rota", "congestionada", "bloqueada", "destaque")

    def __init__(self, spec, md, style, fonts):
        self.kind = spec.get("estilo", "destaque")
        if self.kind not in self.STYLES:
            raise ReelError(f'estilo de via "{self.kind}" inválido. Use: {", ".join(self.STYLES)}')
        poly = md.road_poly(spec["via"], spec.get("de"), spec.get("ate"))
        self.pts = [_dyn(p) for p in poly.pts]
        self.sp = Poly(self.pts)
        self.t0 = float(spec.get("inicio", 0.0))
        self.dur = float(spec.get("duracao", 0.3 if self.kind == "bloqueada" else 1.2))
        self.accent = style.accent
        self.chevron = best_text_on(style.accent)
        self._glow = None

    def end(self):
        return self.t0 + self.dur

    def _glow_mask(self, size):
        if self._glow is None:
            m = Image.new("L", size, 0)
            ImageDraw.Draw(m).line(self.pts, fill=255, width=26 * SS, joint="curve")
            self._glow = m.filter(ImageFilter.GaussianBlur(11 * SS))
        return self._glow

    def draw(self, canvas, t, f):
        if t < self.t0:
            return
        p = ease_in_out(prog(t, self.t0, self.dur))
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        sp = self.sp
        if self.kind == "bloqueada":
            for seg in dashes(sp, 16 * SS, 12 * SS, 0):
                draw_polyline(d, seg, RED + (215,), 6 * SS)
            for frac in (0.3, 0.62):
                (x, y), _ = sp.at(sp.length * frac)
                r, q = 15 * SS, 15 * SS * 0.45
                d.ellipse([x - r, y - r, x + r, y + r], fill=(110, 10, 10, 255),
                          outline=RED + (255,), width=3 * SS)
                d.line([(x - q, y - q), (x + q, y + q)], fill=(255, 255, 255, 255), width=4 * SS)
                d.line([(x - q, y + q), (x + q, y - q)], fill=(255, 255, 255, 255), width=4 * SS)
            composite(canvas, layer, (0, 0), p)
            return
        part = sp.sub(0, sp.length * p)
        if self.kind == "fechada":
            if p >= 1:  # brilho pulsando (loop de 1 s)
                k = 0.35 + 0.4 * (0.5 + 0.5 * math.sin(2 * math.pi * f / CYCLE))
                g = Image.new("RGBA", canvas.size, RED + (0,))
                g.putalpha(self._glow_mask(canvas.size).point(lambda v, k=k: int(v * k)))
                canvas.alpha_composite(g)
            draw_polyline(d, part, RED + (255,), 10 * SS)
            if len(part) > 1:
                for seg in dashes(Poly(part), 10 * SS, 12 * SS, 0):
                    draw_polyline(d, seg, (255, 255, 255, 235), 2 * SS)
        elif self.kind in ("rota", "destaque"):
            draw_polyline(d, part, self.accent + (255,), 10 * SS)
            if p < 1 and part:
                x, y = part[-1]
                r, r2 = 14 * SS, 5 * SS
                d.ellipse([x - r, y - r, x + r, y + r], fill=self.accent + (255,))
                d.ellipse([x - r2, y - r2, x + r2, y + r2], fill=(255, 255, 255, 255))
            elif self.kind == "rota":  # setas correndo no sentido do trajeto
                spacing = 70 * SS
                s = (f % CYCLE) / CYCLE * spacing
                a = 6 * SS
                while s < sp.length:
                    (x, y), (tx, ty) = sp.at(s)
                    nx, ny = -ty, tx
                    d.line([(x - tx * a + nx * a, y - ty * a + ny * a), (x + tx * a, y + ty * a),
                            (x - tx * a - nx * a, y - ty * a - ny * a)],
                           fill=self.chevron + (255,), width=3 * SS, joint="curve")
                    s += spacing
        elif self.kind == "congestionada":
            draw_polyline(d, part, AMBER + (255,), 9 * SS)
            if p >= 1:  # tracejado vermelho andando (loop de 0,5 s)
                off = (f % 15) / 15 * 36 * SS
                for seg in dashes(sp, 18 * SS, 18 * SS, off):
                    draw_polyline(d, seg, RED + (255,), 9 * SS)
        canvas.alpha_composite(layer)


class MarkerLayer:
    """Pino (ou estrela) que cai no lugar, com anel pulsando e rótulo."""

    def __init__(self, spec, md, style, fonts):
        self.x, self.y = anchor_point(spec, md)
        self.t0 = float(spec.get("inicio", 0.0))
        self.icon = spec.get("icone", "pino")
        if self.icon not in ("pino", "estrela"):
            raise ReelError('icone do marcador deve ser "pino" ou "estrela".')
        default = style.accent if self.icon == "pino" else GOLD
        self.color = hex_to_rgb(spec["cor"], "marcador.cor") if spec.get("cor") else default
        self.side = spec.get("lado", "direita")
        self.land = self.t0 + 0.45
        self.label = None
        if spec.get("rotulo"):
            f = fonts.get(23)
            text = str(spec["rotulo"]).upper()
            tr = 1.5 * SS
            top, bot = _ink_extents(f)
            w, h = _tracked_len(f, text, tr) + 32 * SS, top + bot + 22 * SS
            img = Image.new("RGBA", (int(w) + 2, int(h) + 2), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([0, 0, w, h], radius=10 * SS, fill=style.box + (238,))
            d.rectangle([0, 9 * SS, 5 * SS, h - 9 * SS], fill=self.color + (255,))
            draw_text_tracked(d, 18 * SS, h / 2, text, f, (255, 255, 255, 255), tr, "left")
            self.label = img

    def end(self):
        return self.land + 0.6

    def draw(self, canvas, t, f):
        p = prog(t, self.t0, 0.45)
        if p <= 0:
            return
        x, y = _dyn((self.x, self.y))
        T = 150 * SS
        lay = Image.new("RGBA", (T, T), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, cy = T / 2, T / 2 + 25 * SS
        if t >= self.land:
            ph = ((f - int(round(self.land * FPS))) % CYCLE) / CYCLE
            r = (12 + 40 * ph) * SS
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=self.color + (int(220 * (1 - ph)),),
                      width=3 * SS)
        oy = (1 - ease_out_back(p)) * -55 * SS
        if self.icon == "estrela":
            d.polygon(star_points(cx, cy + oy, 21 * SS, 9 * SS), fill=self.color + (255,),
                      outline=(20, 20, 20, 255))
        else:
            hr, hy = 14 * SS, cy + oy - 30 * SS
            d.polygon([(cx - hr * 0.75, hy + hr * 0.5), (cx + hr * 0.75, hy + hr * 0.5),
                       (cx, cy + oy)], fill=self.color + (255,))
            d.ellipse([cx - hr, hy - hr, cx + hr, hy + hr], fill=self.color + (255,),
                      outline=(255, 255, 255, 255), width=4 * SS)
            r3 = hr * 0.35
            d.ellipse([cx - r3, hy - r3, cx + r3, hy + r3], fill=(255, 255, 255, 255))
        composite(canvas, lay, (x - cx, y - cy), clamp01(p * 3))
        if self.label is not None:
            q = ease_out_cubic(prog(t, self.t0 + 0.2, 0.35))
            if q > 0:
                lw, lh = self.label.size
                gap = 28 * SS
                ly = y - lh / 2 - (0 if self.icon == "estrela" else 30 * SS)
                if self.side == "esquerda":
                    lx = x - gap - lw + (1 - q) * 24 * SS
                else:
                    lx = x + gap - (1 - q) * 24 * SS
                composite(canvas, self.label, (lx, ly), q)


class StampLayer:
    """Carimbo inclinado (ex.: FECHADA) que bate na tela."""

    def __init__(self, spec, md, style, fonts):
        self.x, self.y = anchor_point(spec, md)
        self.t0 = float(spec.get("inicio", 0.8))
        color = hex_to_rgb(spec["cor"], "selo.cor") if spec.get("cor") else RED
        f = fonts.get(float(spec.get("tamanho", 44)))
        text = str(spec["texto"]).upper()
        tr = 6 * SS
        top, bot = _ink_extents(f)
        w = _tracked_len(f, text, tr) + 44 * SS
        h = top + bot + 32 * SS
        img = Image.new("RGBA", (int(w) + 12, int(h) + 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([4, 4, w + 4, h + 4], radius=12 * SS, fill=(25, 6, 6, 220),
                            outline=color + (255,), width=6 * SS)
        draw_text_tracked(d, (w + 8) / 2, (h + 8) / 2, text, f, color + (255,), tr)
        self.tile = img.rotate(float(spec.get("rotacao", -8)), expand=True,
                               resample=Image.BICUBIC)

    def end(self):
        return self.t0 + 0.3

    def draw(self, canvas, t, f):
        p = prog(t, self.t0, 0.28)
        if p <= 0:
            return
        sc = 1.55 - 0.55 * ease_out_cubic(p)
        tl = self.tile
        if sc != 1:
            tl = tl.resize((max(1, int(tl.width * sc)), max(1, int(tl.height * sc))), Image.BICUBIC)
        x, y = _dyn((self.x, self.y))
        composite(canvas, tl, (x - tl.width / 2, y - tl.height / 2), clamp01(p * 2))


class TagLayer:
    """Etiqueta na cor de destaque (ex.: 70 MI) que salta sobre a via."""

    def __init__(self, spec, md, style, fonts):
        self.x, self.y = anchor_point(spec, md)
        self.t0 = float(spec.get("inicio", 1.0))
        f = fonts.get(float(spec.get("tamanho", 30)))
        text = str(spec["texto"]).upper()
        tr = 2 * SS
        top, bot = _ink_extents(f)
        w, h = _tracked_len(f, text, tr) + 30 * SS, top + bot + 22 * SS
        img = Image.new("RGBA", (int(w) + 2, int(h) + 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, w, h], radius=12 * SS, fill=style.accent + (255,))
        draw_text_tracked(d, w / 2, h / 2, text, f, style.accent_text + (255,), tr)
        self.tile = img

    def end(self):
        return self.t0 + 0.4

    def draw(self, canvas, t, f):
        p = prog(t, self.t0, 0.4)
        if p <= 0:
            return
        sc = max(0.05, 0.5 + 0.5 * ease_out_back(p))
        tl = self.tile.resize((max(1, int(self.tile.width * sc)), max(1, int(self.tile.height * sc))),
                              Image.BICUBIC)
        x, y = _dyn((self.x, self.y))
        composite(canvas, tl, (x - tl.width / 2, y - tl.height / 2), clamp01(p * 3))


class ShieldLayer:
    """Placa da via ampliada que salta no mapa."""

    def __init__(self, spec, md, style, fonts):
        rid = spec.get("via")
        if rid not in md.roads or not md.roads[rid].get("escudo"):
            raise ReelError(f'A via "{rid}" não tem placa ("escudo") no mapa.')
        e = md.roads[rid]["escudo"]
        spec = dict(spec)
        spec.setdefault("dx", float(e.get("dx", 0)) * 1.3)
        spec.setdefault("dy", float(e.get("dy", 0)))
        self.x, self.y = anchor_point(spec, md, float(e.get("posicao", 0.5)))
        self.t0 = float(spec.get("inicio", 1.0))
        self.tile = shield_tile(fonts, e, float(spec.get("escala", 1.5)))

    def end(self):
        return self.t0 + 0.4

    def draw(self, canvas, t, f):
        p = prog(t, self.t0, 0.4)
        if p <= 0:
            return
        sc = max(0.05, 0.4 + 0.6 * ease_out_back(p))
        tl = self.tile.resize((max(1, int(self.tile.width * sc)), max(1, int(self.tile.height * sc))),
                              Image.BICUBIC)
        x, y = _dyn((self.x, self.y))
        composite(canvas, tl, (x - tl.width / 2, y - tl.height / 2), clamp01(p * 3))


MAP_LAYERS = {"via": ViaLayer, "marcador": MarkerLayer, "selo": StampLayer, "etiqueta": TagLayer,
              "escudo": ShieldLayer}


class MapRenderer:
    """Camadas animadas sobre o mapa base (faixa DYN_Y0..DYN_Y1)."""

    def __init__(self, spec, md, fonts, style):
        self.layers = []
        for i, c in enumerate(spec.get("camadas", [])):
            cls = MAP_LAYERS.get(c.get("tipo"))
            if cls is None:
                raise ReelError(f'Camada de mapa {i}: tipo "{c.get("tipo")}" inválido. '
                                f'Use: {", ".join(MAP_LAYERS)}.')
            try:
                self.layers.append(cls(c, md, style, fonts))
            except KeyError as e:
                raise ReelError(f'Camada de mapa {i} ({c.get("tipo")}): falta o campo {e}.')
        self.size = (W, DYN_Y1 - DYN_Y0)
        self.settle = int(math.ceil(max([l.end() for l in self.layers] + [0.0]) * FPS)) + 1

    def key(self, f):
        return loop_key(f, self.settle)

    def render(self, f):
        canvas = Image.new("RGBA", (W * SS, (DYN_Y1 - DYN_Y0) * SS), (0, 0, 0, 0))
        for layer in self.layers:
            layer.draw(canvas, f / FPS, f)
        return to1x(canvas)


# ---- Painéis (widgets em cartões) -------------------------------------------
class Widget:
    pref_h = 380

    def __init__(self, spec, fonts, style):
        self.spec, self.fonts, self.style = spec, fonts, style
        self.t0 = float(spec.get("inicio", 0.15))

    def setup(self, w, h):
        self.w, self.h = w, h

    def settle(self):
        return 1

    def key(self, f):
        return min(f, self.settle())

    def card(self):
        img = Image.new("RGBA", (_even(self.w * SS), _even(self.h * SS)), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=28 * SS,
                            fill=self.style.box + (int(255 * CARD_ALPHA),))
        return img, d

    def on_card(self, rgb, k):
        """Cor opaca 'sobre o cartão' (evita furos de transparência)."""
        return mix(self.style.box, rgb, k) + (int(255 * CARD_ALPHA),)


class Counter(Widget):
    """Número contando de 0 até o valor, com anel de progresso."""
    pref_h = 400

    def __init__(self, spec, fonts, style):
        super().__init__(spec, fonts, style)
        self.value = float(spec.get("valor", 0))
        self.dec = int(spec.get("casas", 0))
        self.prefix, self.suffix = str(spec.get("prefixo", "")), str(spec.get("sufixo", ""))
        self.label = str(spec.get("rotulo", "")).upper()
        self.dur = float(spec.get("duracao", 1.4))

    def fmt(self, v):
        s = f"{v:,.{self.dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{self.prefix}{s}{self.suffix}"

    def setup(self, w, h):
        super().setup(w, h)
        self.r = min(w * 0.34, (h - 110) / 2)
        self.cy = 26 + self.r + 8
        final, px = self.fmt(self.value), 140
        while px > 30 and self.fonts.get(px).getlength(final) > 2 * self.r * 0.74 * SS:
            px -= 4
        self.nf = self.fonts.get(px)

    def settle(self):
        return int(math.ceil((self.t0 + self.dur) * FPS)) + 1

    def render(self, f):
        t = f / FPS
        p = prog(t, self.t0, self.dur)
        e = 1 - (1 - p) ** 4
        img, d = self.card()
        cx, cy, r = self.w / 2 * SS, self.cy * SS, self.r * SS
        bb = [cx - r, cy - r, cx + r, cy + r]
        d.arc(bb, 0, 360, fill=self.on_card((255, 255, 255), 0.16), width=int(12 * SS))
        if e > 0.002:
            d.arc(bb, -90, -90 + 360 * e, fill=self.style.accent + (255,), width=int(12 * SS))
        d.text((cx, cy), self.fmt(self.value if p >= 1 else self.value * e), font=self.nf,
               fill=(255, 255, 255, 255), anchor="mm")
        if self.label:
            draw_text_tracked(d, cx, (self.cy + self.r + 40) * SS, self.label, self.fonts.get(28),
                              self.style.accent + (255,), 4 * SS)
        return to1x(img)


class Calendar(Widget):
    """Folha de calendário que vira para a tela; o dia ganha um círculo desenhado."""
    pref_h = 400

    def __init__(self, spec, fonts, style):
        super().__init__(spec, fonts, style)
        self.day = str(spec.get("dia", ""))
        self.month = str(spec.get("mes", "")).upper()
        self.week = str(spec.get("semana", "")).upper()

    def setup(self, w, h):
        super().setup(w, h)
        cw = min(w * 0.62, 250)
        ch = min(cw * 1.2, h - 70)
        page = Image.new("RGBA", (_even(cw * SS), _even(ch * SS)), (0, 0, 0, 0))
        d = ImageDraw.Draw(page)
        pw, ph = page.size
        R, hh = 22 * SS, ph * 0.27
        d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=R, fill=(246, 243, 237, 255))
        d.rounded_rectangle([0, 0, pw - 1, hh], radius=R, fill=self.style.accent + (255,),
                            corners=(True, True, False, False))
        draw_text_tracked(d, pw / 2, hh / 2, self.month, self.fonts.get(34),
                          self.style.accent_text + (255,), 5 * SS)
        for fx in (0.3, 0.7):
            r = 7 * SS
            d.ellipse([pw * fx - r, -r * 0.2, pw * fx + r, r * 1.8], fill=(40, 40, 46, 255))
        self.day_cy = hh + (ph - hh) * 0.44
        px = 120
        while px > 30 and self.fonts.get(px).getlength(self.day) > pw * 0.62:
            px -= 4
        d.text((pw / 2, self.day_cy), self.day, font=self.fonts.get(px), fill=(20, 20, 20, 255),
               anchor="mm")
        if self.week:
            draw_text_tracked(d, pw / 2, ph - (ph - hh) * 0.15, self.week, self.fonts.get(22),
                              (95, 95, 95, 255), 3 * SS)
        self.page = page
        self.circle_r = min(pw * 0.36, (ph - hh) * 0.36)

    def settle(self):
        return int(math.ceil((self.t0 + 1.3) * FPS)) + 1

    def render(self, f):
        t = f / FPS
        img, _ = self.card()
        p = prog(t, self.t0, 0.5)
        if p > 0:
            pg = self.page.copy()
            q = ease_in_out(prog(t, self.t0 + 0.65, 0.6))
            if q > 0:
                r, cx, cy = self.circle_r, pg.width / 2, self.day_cy
                ImageDraw.Draw(pg).arc([cx - r, cy - r, cx + r, cy + r], -100, -100 + 360 * q,
                                       fill=self.style.accent + (255,), width=int(6 * SS))
            ph = max(1, int(pg.height * max(0.02, ease_out_back(p))))
            pg = pg.resize((pg.width, ph), Image.BICUBIC)
            composite(img, pg, ((img.width - pg.width) / 2, (img.height - ph) / 2),
                      clamp01(p * 2.5))
        return to1x(img)


def _hm(v, campo):
    m = re.fullmatch(r"\s*(\d{1,2})(?::(\d{2}))?\s*h?\s*", str(v))
    if not m:
        raise ReelError(f'Horário inválido em {campo}: "{v}". Use "HH:MM".')
    return int(m.group(1)) + int(m.group(2) or 0) / 60


def _fmt_h(v):
    v %= 24
    h = int(v)
    m = int(round((v - h) * 60))
    return f"{h}h" if m == 0 else f"{h}h{m:02d}"


class Timeline(Widget):
    """Eixo de horas com faixas (ex.: fechamento norte/sul) crescendo em sequência."""
    pref_h = 330

    def __init__(self, spec, fonts, style):
        super().__init__(spec, fonts, style)
        self.a = _hm(spec.get("de", "0:00"), "linha_do_tempo.de")
        self.b = _hm(spec.get("ate", "23:00"), "linha_do_tempo.ate")
        if self.b <= self.a:
            self.b += 24
        palette = [style.accent, RED, AMBER, (90, 200, 250)]
        self.bands = []
        for i, fx in enumerate(spec.get("faixas", [])):
            s = _hm(fx["inicio"], f"faixas[{i}].inicio")
            e = _hm(fx["fim"], f"faixas[{i}].fim")
            while s < self.a:
                s += 24
            while e <= s:
                e += 24
            det = fx.get("detalhe") or (f"~{e - s:g}h" if fx.get("aprox")
                                        else f"{_fmt_h(s)}–{_fmt_h(e)}")
            self.bands.append(dict(
                s=s, e=e, det=str(det), aprox=bool(fx.get("aprox")), dir=fx.get("sentido"),
                label=str(fx.get("rotulo", "")).upper(),
                col=hex_to_rgb(fx["cor"], "faixa.cor") if fx.get("cor") else palette[i % 4]))

    def settle(self):
        return int(math.ceil((self.t0 + 0.55 + 0.6 * len(self.bands) + 0.6) * FPS)) + 1

    def render(self, f):
        t = f / FPS
        img, d = self.card()
        S_ = SS
        x0, x1 = 40, self.w - 40
        axis_y = self.h - 70
        span = self.b - self.a

        def X(v):
            return x0 + (v - self.a) / span * (x1 - x0)

        a = ease_in_out(prog(t, self.t0, 0.5))
        line_col = self.on_card((255, 255, 255), 0.45)
        if a > 0:
            d.line([(x0 * S_, axis_y * S_), ((x0 + (x1 - x0) * a) * S_, axis_y * S_)],
                   fill=line_col, width=3 * S_)
        hot = {round(b["s"] % 24, 2) for b in self.bands} | {round(b["e"] % 24, 2) for b in self.bands}
        step = 1 if span <= 10 else 2
        hr, fl = math.ceil(self.a), self.fonts.get(20)
        while hr <= self.b + 1e-6:
            xv = X(hr)
            if xv - x0 <= (x1 - x0) * a + 0.5:
                d.line([(xv * S_, (axis_y - 7) * S_), (xv * S_, (axis_y + 7) * S_)], fill=line_col,
                       width=2 * S_)
                col = (255, 255, 255, 255) if round(hr % 24, 2) in hot else self.on_card(LABEL, 0.85)
                draw_text_tracked(d, xv * S_, (axis_y + 30) * S_, _fmt_h(hr), fl, col, 0)
            hr += step
        top, bot = 34, axis_y - 26
        for i, b in enumerate(self.bands):
            g = ease_out_cubic(prog(t, self.t0 + 0.55 + i * 0.6, 0.55))
            if g <= 0:
                continue
            bx0 = X(b["s"])
            bx1 = bx0 + (X(b["e"]) - bx0) * g
            col = b["col"]
            d.rounded_rectangle([bx0 * S_, top * S_, bx1 * S_, bot * S_], radius=14 * S_,
                                fill=col + (255,))
            if b["aprox"]:  # início aproximado: borda esquerda esmaecida
                fw = int(min(48.0, (bx1 - bx0) * 0.5) * S_)
                for k in range(fw):
                    kk = k / max(1, fw)
                    alpha = int(255 * (CARD_ALPHA + (1 - CARD_ALPHA) * kk))
                    d.line([(bx0 * S_ + k, top * S_), (bx0 * S_ + k, bot * S_)],
                           fill=mix(self.style.box, col, kk) + (alpha,))
            la = clamp01((g - 0.7) / 0.3)
            if la > 0:
                tc = mix(col, best_text_on(col), la) + (255,)
                cx, cy = (bx0 + bx1) / 2, (top + bot) / 2
                f1, f2 = self.fonts.get(30), self.fonts.get(22)
                lw = _tracked_len(f1, b["label"], 3 * S_) / S_
                aw = 18 if b["dir"] in ("norte", "sul") else 0
                ag = 12 if aw else 0
                ax = cx - (aw + ag + lw) / 2
                if aw:
                    draw_arrow(d, (ax + aw / 2) * S_, (cy - 16) * S_, 20 * S_, b["dir"] == "norte", tc)
                draw_text_tracked(d, (ax + aw + ag) * S_, (cy - 16) * S_, b["label"], f1, tc, 3 * S_,
                                  "left")
                draw_text_tracked(d, cx * S_, (cy + 22) * S_, b["det"], f2, tc, 1 * S_)
        return to1x(img)


ICONS = ("relogio", "casa", "carro", "alerta")


def _icon_static(d, kind, cx, cy, r, col, hole):
    if kind == "relogio":
        w = max(2, int(r * 0.13))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)
        for k in range(12):
            a = math.radians(k * 30)
            r1 = r * (0.62 if k % 3 == 0 else 0.74)
            d.line([(cx + math.cos(a) * r1, cy + math.sin(a) * r1),
                    (cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82)], fill=col,
                   width=max(2, int(r * (0.09 if k % 3 == 0 else 0.05))))
    elif kind == "casa":
        d.polygon([(cx - r * 0.95, cy - r * 0.05), (cx, cy - r * 0.9), (cx + r * 0.95, cy - r * 0.05)],
                  fill=col)
        d.rectangle([cx - r * 0.62, cy - r * 0.12, cx + r * 0.62, cy + r * 0.8], fill=col)
        d.rectangle([cx - r * 0.18, cy + r * 0.28, cx + r * 0.18, cy + r * 0.8], fill=hole)
    elif kind == "carro":
        d.rounded_rectangle([cx - r, cy - r * 0.15, cx + r, cy + r * 0.45], radius=r * 0.2, fill=col)
        d.polygon([(cx - r * 0.55, cy - r * 0.15), (cx - r * 0.3, cy - r * 0.62),
                   (cx + r * 0.35, cy - r * 0.62), (cx + r * 0.62, cy - r * 0.15)], fill=col)
        for wx in (-0.55, 0.55):
            rr = r * 0.26
            d.ellipse([cx + wx * r - rr, cy + r * 0.45 - rr, cx + wx * r + rr, cy + r * 0.45 + rr],
                      fill=hole, outline=col, width=max(2, int(r * 0.1)))
    elif kind == "alerta":
        d.polygon([(cx, cy - r * 0.95), (cx + r, cy + r * 0.8), (cx - r, cy + r * 0.8)], fill=col)
        d.rectangle([cx - r * 0.09, cy - r * 0.35, cx + r * 0.09, cy + r * 0.3], fill=hole)
        d.ellipse([cx - r * 0.11, cy + r * 0.45, cx + r * 0.11, cy + r * 0.67], fill=hole)


class Icons(Widget):
    """Cartões com ícones que saltam em sequência (relógio com ponteiro girando)."""
    pref_h = 330

    def __init__(self, spec, fonts, style):
        super().__init__(spec, fonts, style)
        self.items = list(spec.get("itens") or [])
        if not self.items:
            raise ReelError('Painel "icones" precisa de "itens".')
        for it in self.items:
            if it.get("icone") not in ICONS:
                raise ReelError(f'icone "{it.get("icone")}" inválido. Use: {", ".join(ICONS)}.')

    def setup(self, w, h):
        super().setup(w, h)
        n, self.gap = len(self.items), 24
        self.cw = (w - self.gap * (n - 1)) / n
        self.cards, self.geo = [], []
        for it in self.items:
            img = Image.new("RGBA", (_even(self.cw * SS), _even(h * SS)), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=26 * SS,
                                fill=self.style.box + (int(255 * CARD_ALPHA),))
            cx, cy, r = img.width / 2, (40 + 70) * SS, 70 * SS
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=self.style.accent + (255,))
            ir = r * 0.55
            _icon_static(d, it["icone"], cx, cy, ir, self.style.accent_text + (255,),
                         self.style.accent + (255,))
            label = str(it.get("rotulo", "")).upper()
            px = 30
            while px > 16 and _tracked_len(self.fonts.get(px), label, 3 * SS) > (self.cw - 36) * SS:
                px -= 2
            draw_text_tracked(d, cx, (h - 62) * SS, label, self.fonts.get(px),
                              (255, 255, 255, 255), 3 * SS)
            self.cards.append(img)
            self.geo.append((cx, cy, ir))

    def settle(self):
        return int(math.ceil((self.t0 + 0.25 * (len(self.items) - 1) + 0.45) * FPS)) + 1

    def key(self, f):
        if any(it["icone"] == "relogio" for it in self.items):
            return loop_key(f, self.settle())
        return min(f, self.settle())

    def render(self, f):
        t = f / FPS
        img = Image.new("RGBA", (_even(self.w * SS), _even(self.h * SS)), (0, 0, 0, 0))
        col = self.style.accent_text + (255,)
        for i, card in enumerate(self.cards):
            p = prog(t, self.t0 + 0.25 * i, 0.45)
            if p <= 0:
                continue
            c = card
            if self.items[i]["icone"] == "relogio":  # ponteiro: 1 volta por segundo
                c = card.copy()
                d = ImageDraw.Draw(c)
                cx, cy, r = self.geo[i]
                ah, am = math.radians(-150), math.radians(f * 12 - 90)
                d.line([(cx, cy), (cx + math.cos(ah) * r * 0.42, cy + math.sin(ah) * r * 0.42)],
                       fill=col, width=int(r * 0.14))
                d.line([(cx, cy), (cx + math.cos(am) * r * 0.66, cy + math.sin(am) * r * 0.66)],
                       fill=col, width=int(r * 0.09))
                rr = r * 0.11
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
            s = max(0.05, 0.6 + 0.4 * ease_out_back(p))
            if abs(s - 1) > 1e-3:
                c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.BICUBIC)
            x0 = i * (self.cw + self.gap) * SS + (card.width - c.width) / 2
            composite(img, c, (x0, (card.height - c.height) / 2), clamp01(p * 2.5))
        return to1x(img)


WIDGETS = {"contador": Counter, "calendario": Calendar, "linha_do_tempo": Timeline,
           "icones": Icons}


class PanelRenderer:
    """Um ou mais widgets lado a lado, acima do texto."""

    def __init__(self, specs, fonts, style):
        if isinstance(specs, dict):
            specs = [specs]
        self.widgets = []
        for i, s in enumerate(specs):
            cls = WIDGETS.get(s.get("tipo"))
            if cls is None:
                raise ReelError(f'Painel {i}: tipo "{s.get("tipo")}" inválido. '
                                f'Use: {", ".join(WIDGETS)}.')
            try:
                self.widgets.append(cls(s, fonts, style))
            except KeyError as e:
                raise ReelError(f'Painel {i} ({s.get("tipo")}): falta o campo {e}.')
        n, self.gap = len(self.widgets), 24
        self.ww = (CONTENT_W - self.gap * (n - 1)) / n
        h = max(w.pref_h for w in self.widgets)
        for w in self.widgets:
            w.setup(self.ww, h)
        self.size = (CONTENT_W, h)
        self.settle = max(w.settle() for w in self.widgets)

    def key(self, f):
        return tuple(w.key(f) for w in self.widgets)

    def render(self, f):
        canvas = Image.new("RGBA", self.size, (0, 0, 0, 0))
        for i, w in enumerate(self.widgets):
            composite(canvas, w.render(f), (i * (self.ww + self.gap), 0))
        return canvas


def write_sequence(renderer, nframes, outdir: Path, stem: str):
    """Grava uma sequência PNG; quadros repetidos são reaproveitados do cache."""
    cache = {}
    for f in range(nframes):
        k = renderer.key(f)
        if k not in cache:
            tmp = outdir / f"{stem}__tmp.png"
            save_png(renderer.render(f), tmp)
            cache[k] = tmp.read_bytes()
            tmp.unlink()
        (outdir / f"{stem}_{f:05d}.png").write_bytes(cache[k])
    return str(outdir / f"{stem}_%05d.png"), len(cache)


def prepare_maps(scenes, style, fonts, tmp: Path, json_dir: Path):
    """Renderiza mapa base + camadas animadas de cada tela com "mapa"."""
    assets, bases = {}, {}
    for i, sc in enumerate(scenes):
        spec = sc.item.get("mapa")
        if not spec:
            continue
        if not isinstance(spec, dict):
            raise ReelError('"mapa" deve ser um objeto { "base": ..., "camadas": [...] }.')
        name = str(spec.get("base", "sul_da_florida"))
        md = load_map(name, json_dir)
        if name not in bases:
            bases[name] = tmp / f"mapa_base_{len(bases)}.png"
            render_base_map(md, fonts, bases[name])
        pattern, uniq = write_sequence(MapRenderer(spec, md, fonts, style), sc.frames, tmp,
                                       f"mapa{i}")
        assets[i] = (str(bases[name]), pattern)
        log(f"  mapa ({sc.kind}{' ' + str(sc.index) if sc.index else ''}): {uniq} quadros únicos")
    return assets


def scene_name(sc):
    return sc.kind + (str(sc.index) if sc.index else "")


SIZES = {  # (máx, mín, linhas[, mín em uma linha]) por tipo de texto
    False: dict(hook=(96, 60, 5), chip=(120, 64, 2, 88), body=(64, 44, 4), prat=(78, 50, 4),
                cta=(84, 52, 4)),
    True: dict(hook=(84, 52, 4), chip=(100, 56, 2, 76), body=(56, 40, 4), prat=(64, 44, 3),
               cta=(84, 52, 4)),
}


def build_elements(scenes, style: Style, fonts: FontBank, tmp: Path, practice_label: str):
    elements = []
    block_kw = dict(text_rgb=style.text, hi_rgb=style.accent, box_rgba=style.box_rgba,
                    padx=26, pady=16, gap=8, radius=14)
    tag_kw = dict(tracking=5, text_rgb=style.accent, box_rgba=style.box + (int(255 * 0.88),),
                  padx=22, pady=13, radius=30)
    last = scenes[-1]

    def add(name, img1x, x, y, sc, delay, kind="static", seq=None):
        start, frames = sc.start + delay, sc.frames - delay
        a = img1x.getchannel("A").getbbox() or (0, 0, img1x.width, img1x.height)
        w, h = img1x.size
        if kind == "pop":
            path, pw, ph, w, h = seq
            x, y = x - pw, y - ph
            a = (a[0] + pw, a[1] + ph, a[2] + pw, a[3] + ph)
        elif kind == "seq":
            path = seq
        else:
            path = str(tmp / f"{name}.png")
            save_png(img1x, Path(path))
        elements.append(Element(name, path, x, y, w, h, start, frames,
                                fade_out=sc is not last, kind=kind, ink=a))

    for idx, sc in enumerate(scenes):
        it = sc.item
        name = scene_name(sc)
        mask = highlight_mask(it["texto"], it.get("destaque"), style.numbers)
        mode, anchor, shift = "center", None, 0
        if it.get("painel"):
            panel = PanelRenderer(it["painel"], fonts, style)
            pattern, _ = write_sequence(panel, sc.frames, tmp, f"painel{idx}")
            settled = panel.render(min(panel.settle, sc.frames - 1))
            add(f"{name}_painel", settled, SIDE, PANEL_Y, sc, 0, kind="seq", seq=pattern)
            mode, anchor, shift = "top", PANEL_Y + panel.size[1] + PANEL_GAP, 6
        elif it.get("mapa"):
            mode, anchor = "bottom", MAP_TEXT_BOTTOM
        sz = SIZES[mode != "center"]
        st = [s + shift for s in STAGGER]

        if sc.kind in ("gancho", "cta"):
            mx, mn, ml = sz["hook" if sc.kind == "gancho" else "cta"]
            body = to1x(render_block(it["texto"], mask, fonts, mx, mn, ml, CONTENT_W, **block_kw))
            pos = stack_group([body], [], mode, anchor)
            add(name, body, *pos[0], sc, st[0])
        elif sc.kind == "dica":
            tag = to1x(render_tag(f"DICA {sc.index}", fonts, 30, **tag_kw))
            dest = it.get("destaque")
            kw_text = (str(dest[0]) if dest else "") if isinstance(dest, list) else str(dest or "")
            kw_text = kw_text.strip() if it.get("mostrar_destaque", True) else ""
            chip_ss = None
            if kw_text:
                cmx, cmn, cml, c1 = sz["chip"]
                chip_ss = render_block(kw_text, [False] * len(kw_text), fonts, cmx, cmn, cml,
                                       CONTENT_W, text_rgb=style.accent_text,
                                       hi_rgb=style.accent_text, box_rgba=style.accent + (255,),
                                       padx=30, pady=18, gap=6, radius=18, one_line_min=c1)
            bmx, bmn, bml = sz["body"]
            body = to1x(render_block(it["texto"], mask, fonts, bmx, bmn, bml, CONTENT_W, **block_kw))
            imgs = [tag] + ([to1x(chip_ss)] if chip_ss else []) + [body]
            pos = stack_group(imgs, [18, 24] if chip_ss else [20], mode, anchor)
            add(f"{name}_tag", tag, *pos[0], sc, st[0])
            if chip_ss:
                pop = write_pop_frames(chip_ss, tmp, f"{name}_chip")
                add(f"{name}_chip", imgs[1], *pos[1], sc, st[1], kind="pop", seq=pop)
            add(f"{name}_texto", body, *pos[-1], sc, st[2])
        else:  # pratica
            tag = to1x(render_tag(practice_label.upper(), fonts, 30, **tag_kw))
            pmx, pmn, pml = sz["prat"]
            body = to1x(render_block(it["texto"], mask, fonts, pmx, pmn, pml, CONTENT_W, **block_kw))
            pos = stack_group([tag, body], [20], mode, anchor)
            add(f"{name}_tag", tag, *pos[0], sc, st[0])
            add(f"{name}_texto", body, *pos[1], sc, st[1])
        if it.get("mapa") and pos[0][1] < MAP_FOCUS_BOTTOM:
            log(f"Aviso: na tela {name} o texto cobre a parte de baixo do mapa "
                f"(começa em y={pos[0][1]}). Encurte o texto se algo importante sumir.")
    return elements


# --------------------------------------------------------------------------- #
# Fundos
# --------------------------------------------------------------------------- #
def natural_key(p: Path):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def list_backgrounds(folder):
    if not folder:
        return []
    p = Path(folder).expanduser()
    if not p.is_dir():
        raise ReelError(f"Pasta de fundos não encontrada: {p}")
    files = [f for f in p.iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT | VID_EXT]
    skipped = [f.name for f in p.iterdir() if f.is_file() and not f.name.startswith(".")
               and f.suffix.lower() not in IMG_EXT | VID_EXT]
    if skipped:
        log(f"Aviso: ignorando arquivos sem formato suportado: {', '.join(sorted(skipped))}")
    return sorted(files, key=natural_key)


def prep_photo(src: Path, dst: Path):
    """Corrige rotação EXIF e recorta para 9:16 cobrindo a tela (resolução de trabalho)."""
    try:
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
    except Exception as e:  # noqa: BLE001
        raise ReelError(f"Não consegui abrir a foto {src.name}: {e}")
    bw, bh = IMG_WORK
    s = max(bw / im.width, bh / im.height)
    rw, rh = max(bw, int(math.ceil(im.width * s))), max(bh, int(math.ceil(im.height * s)))
    im = im.resize((rw, rh), Image.LANCZOS)
    left, top = (rw - bw) // 2, (rh - bh) // 2
    im.crop((left, top, left + bw, top + bh)).save(dst, format="PNG", compress_level=1)


def make_fallback_bg(dst: Path):
    """Degradê 'pôr do sol em Miami' usado quando não há fundos."""
    stops = [(0.0, (10, 22, 52)), (0.45, (52, 30, 92)), (0.75, (150, 52, 104)),
             (1.0, (238, 120, 60))]
    bw, bh = IMG_WORK
    col = Image.new("RGB", (1, bh))
    for y in range(bh):
        v = y / (bh - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= v <= p1:
                t = (v - p0) / (p1 - p0)
                col.putpixel((0, y), tuple(int(round(a + (b - a) * t)) for a, b in zip(c0, c1)))
                break
    col.resize((bw, bh), Image.NEAREST).save(dst, format="PNG", compress_level=1)


@dataclass
class BgSeg:
    kind: str          # arquivo | degrade | mapa
    src: object        # Path do arquivo ou None
    frames: int
    scene: int         # primeira tela do segmento
    last: int          # última tela do segmento
    offset: int = 0    # frames já usados deste vídeo (continua de onde parou)


def plan_backgrounds(files, scenes):
    """Telas com mapa usam o mapa; as demais recebem os fundos em ordem.

    Cortes de fundo sempre coincidem com trocas de tela.
    """
    free = [i for i, s in enumerate(scenes) if not s.item.get("mapa")]
    assign = {}
    if files and free:
        if len(files) > len(free):
            log(f"Aviso: {len(files)} fundos para {len(free)} telas sem mapa; "
                f"usando os {len(free)} primeiros.")
            files = files[:len(free)]
        k, n = len(files), len(free)
        sizes = [n // k + (1 if j < n % k else 0) for j in range(k)]
        pos = 0
        for src, size in zip(files, sizes):
            for i in free[pos:pos + size]:
                assign[i] = src
            pos += size
    segs, used = [], {}
    for i, sc in enumerate(scenes):
        if sc.item.get("mapa"):
            segs.append(BgSeg("mapa", None, sc.frames, i, i))
            continue
        src = assign.get(i)
        kind = "arquivo" if src else "degrade"
        prev = segs[-1] if segs else None
        if prev and prev.kind == kind and prev.src == src and prev.last == i - 1:
            prev.frames += sc.frames
            prev.last = i
        else:
            segs.append(BgSeg(kind, src, sc.frames, i, i, used.get(src, 0)))
        used[src] = used.get(src, 0) + sc.frames
    return segs


# --------------------------------------------------------------------------- #
# FFmpeg
# --------------------------------------------------------------------------- #
def require_tools():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise ReelError(f"{tool} não encontrado no PATH. Instale o FFmpeg (https://ffmpeg.org).")


def probe_duration(path: Path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def zoom_expr(nf: int) -> str:
    return (f"zoompan=z='1+{ZOOM_END - 1:.4f}*on/{max(nf - 1, 1)}'"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'")


def build_ffmpeg(bg_plan, map_assets, tmp: Path, chrome_png, progress, elements, total, audio,
                 output):
    cmd = ["ffmpeg", "-hide_banner", "-y", "-loglevel", "error", "-stats"]
    fc, labels = [], []
    idx = 0
    for k, seg in enumerate(bg_plan):
        nf = seg.frames
        if seg.kind == "mapa":
            base_png, dyn = map_assets[seg.scene]
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{(nf + 2) / FPS:.3f}",
                    "-i", base_png, "-framerate", str(FPS), "-start_number", "0", "-i", dyn]
            fc.append(f"[{idx}:v]format=yuv444p,trim=end_frame={nf},settb=1/{FPS},setpts=N[mb{k}]")
            fc.append(f"[{idx + 1}:v]format=rgba,trim=end_frame={nf},settb=1/{FPS},"
                      f"setpts=N[md{k}]")
            fc.append(f"[mb{k}][md{k}]overlay=0:{DYN_Y0}:format=yuv444,setsar=1[bg{k}]")
            idx += 2
        elif seg.kind == "degrade" or seg.src.suffix.lower() in IMG_EXT:
            prepped = tmp / f"bg{k:02d}.png"
            if seg.kind == "degrade":
                make_fallback_bg(prepped)
            else:
                prep_photo(seg.src, prepped)
            cmd += ["-i", str(prepped)]
            fc.append(f"[{idx}:v]format=yuv444p,{zoom_expr(nf)}:d={nf}:s={W}x{H}:fps={FPS},"
                      f"setsar=1,trim=end_frame={nf},settb=1/{FPS},setpts=N[bg{k}]")
            idx += 1
        else:
            seek = []
            if seg.offset:
                vd = probe_duration(seg.src) or 0.0
                off = (seg.offset / FPS) % vd if vd > 0.2 else 0.0
                seek = ["-ss", f"{off:.3f}"] if off > 0 else []
            cmd += ["-stream_loop", "-1"] + seek + ["-t", f"{nf / FPS + 0.5:.3f}", "-i", str(seg.src)]
            vw, vh = VID_WORK
            fc.append(f"[{idx}:v]fps={FPS},scale={vw}:{vh}:force_original_aspect_ratio=increase"
                      f":flags=bicubic,crop={vw}:{vh},setsar=1,format=yuv444p,"
                      f"{zoom_expr(nf)}:d=1:s={W}x{H}:fps={FPS},setsar=1,"
                      f"trim=end_frame={nf},settb=1/{FPS},setpts=N[bg{k}]")
            idx += 1
        labels.append(f"[bg{k}]")
    if len(labels) > 1:
        fc.append(f"{''.join(labels)}concat=n={len(labels)}:v=1:a=0,format=yuv444p[base]")
    else:
        fc.append(f"{labels[0]}format=yuv444p[base]")

    cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{total / FPS + 0.2:.3f}",
            "-i", str(chrome_png)]
    fc.append(f"[{idx}:v]format=rgba,trim=end_frame={total},settb=1/{FPS},setpts=N[chrome]")
    fc.append("[base][chrome]overlay=0:0:format=yuv444[v0]")
    idx += 1

    prog_pattern, prog_box, _ = progress
    cmd += ["-framerate", str(FPS), "-start_number", "0", "-i", prog_pattern]
    fc.append(f"[{idx}:v]format=rgba,settb=1/{FPS},setpts=N[prog]")
    fc.append(f"[v0][prog]overlay={prog_box[0]}:{prog_box[1]}:format=yuv444[v1]")
    idx += 1
    cur = "v1"

    for j, el in enumerate(elements):
        pre, fi = "", FADE_IN
        if el.kind == "pop":
            cmd += ["-framerate", str(FPS), "-start_number", "0", "-i", el.path]
            pre, fi = f"tpad=stop_mode=clone:stop={max(0, el.frames - POP_FRAMES)},", CHIP_FADE_IN
        elif el.kind == "seq":
            cmd += ["-framerate", str(FPS), "-start_number", "0", "-i", el.path]
        else:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t",
                    f"{(el.frames + 2) / FPS:.3f}", "-i", el.path]
        chain = (f"[{idx}:v]format=rgba,{pre}trim=end_frame={el.frames},"
                 f"fade=t=in:start_frame=0:nb_frames={fi}:alpha=1")
        if el.fade_out:
            chain += f",fade=t=out:start_frame={el.frames - FADE_OUT}:nb_frames={FADE_OUT}:alpha=1"
        chain += f",settb=1/{FPS},setpts=PTS-STARTPTS+{el.start}[e{j}]"
        fc.append(chain)
        t0 = el.start / FPS
        y_expr = f"{el.y}+{SLIDE_PX}*pow(1-clip((t-{t0:.6f})/{FADE_IN / FPS:.6f},0,1),3)"
        fc.append(f"[{cur}][e{j}]overlay=x={el.x}:y='{y_expr}':eof_action=pass"
                  f":format=yuv444[o{j}]")
        cur = f"o{j}"
        idx += 1

    fc.append(f"[{cur}]format=yuv420p[vout]")
    maps = ["-map", "[vout]"]
    dur = total / FPS
    if audio:
        cmd += ["-i", str(audio)]
        fade_st = max(0.0, dur - 0.5)
        fc.append(f"[{idx}:a:0]aresample=48000,apad=whole_dur={dur:.6f},atrim=end={dur:.6f},"
                  f"afade=t=out:st={fade_st:.6f}:d=0.5[aout]")
        maps += ["-map", "[aout]"]
        idx += 1

    cmd += ["-filter_complex", ";".join(fc)] + maps
    cmd += ["-frames:v", str(total), "-r", str(FPS),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high",
            "-pix_fmt", "yuv420p", "-threads", "4", "-g", str(FPS * 2)]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    else:
        cmd += ["-an"]
    cmd += ["-t", f"{dur:.6f}", "-map_metadata", "-1", "-map_chapters", "-1",
            "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
            "-movflags", "+faststart", str(output)]
    return cmd


# --------------------------------------------------------------------------- #
# Verificação
# --------------------------------------------------------------------------- #
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def margin_checks(elements, topbar_box, prog_box):
    rows = []
    boxes = [("barra_superior", topbar_box, 0), ("barra_progresso", prog_box, 0),
             ("faixa_do_mapa", (0, DYN_Y0, W, DYN_Y1), 0)]
    for el in elements:
        l, t, r, b = el.ink
        boxes.append((el.name, (el.x + l, el.y + t, el.x + r, el.y + b), SLIDE_PX))
    for name, (l, t, r, b), slide in boxes:
        side_ok = (l >= SAFE_SIDE and r <= W - SAFE_SIDE) or name == "faixa_do_mapa"
        ok = t >= SAFE_TOP and b + slide <= H - SAFE_BOTTOM and side_ok
        rows.append((name, ok, f"x {l}-{r}, y {t}-{b} (+{slide}px na entrada)"))
    return rows


def verify(output: Path, scenes, total, elements, topbar_box, prog_box, has_audio):
    log("\n== Verificação ==")
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                        "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,"
                        "nb_read_frames,profile:format=duration", "-of", "json", str(output)],
                       capture_output=True, text=True)
    info = json.loads(r.stdout or "{}")
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    fdur = float(info.get("format", {}).get("duration", 0))
    exp = total / FPS
    checks = [
        ("resolução 1080x1920", v.get("width") == W and v.get("height") == H,
         f"{v.get('width')}x{v.get('height')}"),
        ("30 fps", v.get("r_frame_rate") == f"{FPS}/1", v.get("r_frame_rate")),
        ("H.264 yuv420p", v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p",
         f"{v.get('codec_name')} {v.get('profile')} {v.get('pix_fmt')}"),
        ("frames = soma das telas", int(v.get("nb_read_frames", -1)) == total,
         f"{v.get('nb_read_frames')} de {total}"),
        ("duração = gancho+dicas+prática+CTA", abs(fdur - exp) <= 1.0 / FPS + 1e-3,
         f"{fdur:.3f}s (esperado {exp:.3f}s)"),
        ("áudio AAC" if has_audio else "sem áudio",
         (a is not None and a.get("codec_name") == "aac") if has_audio else a is None,
         a.get("codec_name") if a else "nenhuma faixa"),
    ]
    checks += [(f"margem: {n}", ok, d) for n, ok, d in margin_checks(elements, topbar_box,
                                                                       prog_box)]
    width = max(len(c[0]) for c in checks)
    for name, ok, detail in checks:
        log(f"  [{'OK' if ok else 'FALHA':5}] {name.ljust(width)}  {detail}")

    shots_dir = output.with_name(output.stem + "_verificacao")
    shots_dir.mkdir(exist_ok=True)
    for old in shots_dir.glob("*.png"):
        old.unlink()
    shots = []
    settle = STAGGER[-1] + 6 + FADE_IN + 3
    for i, sc in enumerate(scenes):  # um quadro "assentado" de cada tela
        f = sc.start + min(max(settle, int(sc.frames * 0.6)), sc.frames - FADE_OUT - 2)
        out = shots_dir / f"{i:02d}_{scene_name(sc)}_{f / FPS:06.2f}s.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(output), "-vf",
                        f"select=eq(n\\,{f})", "-frames:v", "1", str(out)], check=True)
        shots.append(str(out))
    log(f"  {len(shots)} quadros (um por tela) em: {shots_dir}")
    report = {"arquivo": str(output), "sha256": sha256(output), "frames": total,
              "duracao": exp, "checagens": [{"nome": n, "ok": ok, "detalhe": d}
                                            for n, ok, d in checks], "frames_extraidos": shots}
    (shots_dir / "relatorio.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                              encoding="utf-8")
    return all(ok for _, ok, _ in checks)


# --------------------------------------------------------------------------- #
# Principal
# --------------------------------------------------------------------------- #
def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Gera Reels 'DICAS DE MIAMI' (1080x1920, 30 fps) a partir de um JSON.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="JSON com gancho, dicas, prática e cores")
    ap.add_argument("--bg", help="pasta com vídeos/fotos de fundo (em ordem)")
    ap.add_argument("--audio", help="narração ou música (opcional)")
    ap.add_argument("--cor-destaque", dest="cor_destaque",
                    help=f"cor de destaque em hexadecimal (padrão {DEFAULT_ACCENT})")
    ap.add_argument("--duracao-dica", dest="duracao_dica", type=float, default=None,
                    help="segundos por dica (padrão 5)")
    ap.add_argument("--duracao-gancho", dest="duracao_gancho", type=float, default=None)
    ap.add_argument("--duracao-pratica", dest="duracao_pratica", type=float, default=None)
    ap.add_argument("--duracao-cta", dest="duracao_cta", type=float, default=None)
    ap.add_argument("--output", required=True, help="caminho do .mp4 final")
    ap.add_argument("--fonte", help="caminho de uma fonte bold (.ttf/.otf)")
    ap.add_argument("--perfil", help=f"@ do CTA padrão (padrão {DEFAULT_HANDLE})")
    ap.add_argument("--teste", type=float, default=None,
                    help="reescala tudo para N segundos (render de teste)")
    ap.add_argument("--verificar", action="store_true",
                    help="checa a saída com ffprobe e extrai um quadro de cada tela")
    ap.add_argument("--manter-temp", dest="manter_temp", action="store_true")
    args = ap.parse_args(argv)
    if args.teste is not None and args.teste <= 0:
        ap.error("--teste precisa ser positivo")
    return args


def run(args) -> int:
    require_tools()
    in_path = Path(args.input).expanduser().resolve()
    data = load_input(in_path)
    if not isinstance(data, dict):
        raise ReelError("O JSON deve ser um objeto { ... }.")

    accent = hex_to_rgb(args.cor_destaque or data.get("cor_destaque") or DEFAULT_ACCENT,
                        "cor_destaque")
    box = hex_to_rgb(data.get("cor_caixa", DEFAULT_BOX), "cor_caixa")
    accent_text = (hex_to_rgb(data["cor_texto_destaque"], "cor_texto_destaque")
                   if data.get("cor_texto_destaque") else best_text_on(accent))
    style = Style(accent=accent, accent_text=accent_text, box=box,
                  box_alpha=min(1.0, max(0.0, float(data.get("opacidade_caixa",
                                                             DEFAULT_BOX_ALPHA)))),
                  text=hex_to_rgb(data.get("cor_texto", "#FFFFFF"), "cor_texto"),
                  darken=min(0.9, max(0.0, float(data.get("escurecimento", 0.12)))),
                  numbers=bool(data.get("destacar_numeros", True)))

    scenes = build_scenes(data, args)
    total = sum(s.frames for s in scenes)

    bg_dir = args.bg
    if not bg_dir and data.get("fundo"):
        bg_dir = str((in_path.parent / data["fundo"]).resolve())
    bg_files = list_backgrounds(bg_dir)
    bg_plan = plan_backgrounds(bg_files, scenes)
    if any(s.kind == "degrade" for s in bg_plan):
        log("Aviso: nenhum fundo encontrado; usando degradê de reserva nas telas sem mapa.")

    audio = Path(args.audio).expanduser() if args.audio else None
    if audio and not audio.is_file():
        raise ReelError(f"Áudio não encontrado: {audio}")

    out = Path(args.output).expanduser().resolve()
    if out.suffix.lower() != ".mp4":
        raise ReelError("--output deve terminar em .mp4")
    out.parent.mkdir(parents=True, exist_ok=True)

    font_path, font_name = find_font(args.fonte)
    fonts = FontBank(font_path)

    log(f"Fonte: {font_name}")
    log("Linha do tempo:")
    for sc in scenes:
        label = sc.kind.upper() + (f" {sc.index}" if sc.index else "")
        extra = " [mapa]" if sc.item.get("mapa") else " [painel]" if sc.item.get("painel") else ""
        log(f"  {sc.start / FPS:6.2f}s - {(sc.start + sc.frames) / FPS:6.2f}s  "
            f"{label:8} {sc.item['texto']}{extra}")
    log(f"  total {total / FPS:.2f}s ({total} frames)")
    for seg in bg_plan:
        what = {"mapa": "mapa animado", "degrade": "degradê"}.get(seg.kind)
        log(f"  fundo: {what or seg.src.name} ({seg.frames / FPS:.2f}s)")
    if audio:
        ad = probe_duration(audio)
        if ad is not None and abs(ad - total / FPS) > 0.5:
            log(f"Aviso: o áudio tem {ad:.2f}s e o vídeo {total / FPS:.2f}s. "
                + ("O excesso será cortado." if ad > total / FPS else
                   "O final ficará em silêncio.")
                + " Ajuste 'duracao' de cada item para sincronizar.")

    tmp = Path(tempfile.mkdtemp(prefix="dicas_miami_"))
    try:
        log("Gerando gráficos...")
        topbar_box = make_chrome(style, fonts, str(data.get("selo", DEFAULT_SEAL)),
                                 tmp / "chrome.png")
        progress = make_progress(scenes, style, fonts, tmp / "progresso")
        map_assets = prepare_maps(scenes, style, fonts, tmp, in_path.parent)
        elements = build_elements(scenes, style, fonts, tmp,
                                  str(data.get("rotulo_pratica", DEFAULT_PRACTICE_LABEL)))
        bad = [r for r in margin_checks(elements, topbar_box, progress[1]) if not r[1]]
        if bad:
            raise ReelError("Elemento fora da área segura: "
                            + "; ".join(f"{n} ({d})" for n, _, d in bad))
        cmd = build_ffmpeg(bg_plan, map_assets, tmp, tmp / "chrome.png", progress, elements,
                           total, audio, out)
        log("Renderizando com FFmpeg...")
        res = subprocess.run(cmd)
        if res.returncode != 0:
            raise ReelError("FFmpeg falhou (veja a mensagem acima). "
                            "Rode com --manter-temp para inspecionar os arquivos.")
    finally:
        if args.manter_temp:
            log(f"Arquivos temporários mantidos em: {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)

    log(f"\nPronto: {out}")
    log(f"SHA-256: {sha256(out)}")
    if args.verificar:
        ok = verify(out, scenes, total, elements, topbar_box, progress[1], bool(audio))
        log("Todas as checagens passaram." if ok else "Há checagens com FALHA.")
        return 0 if ok else 2
    return 0


def main(argv=None) -> int:
    try:
        return run(parse_args(argv))
    except ReelError as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrompido.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
