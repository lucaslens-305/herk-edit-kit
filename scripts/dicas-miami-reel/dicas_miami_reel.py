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
    "gancho": "3 praias de Miami que quase ninguém conhece",
    "dicas": [
      {"texto": "Crandon Park: estacionamento $7 o dia todo", "destaque": "$7"},
      {"texto": "Bill Baggs: farol histórico e mar calmo", "destaque": "mar calmo"},
      {"texto": "Haulover: única praia de nudismo da Flórida", "destaque": "Haulover",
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
    from PIL import Image, ImageDraw, ImageFont, ImageOps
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
    pop: bool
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


def stack_group(imgs, gaps):
    """Centraliza um grupo de imagens na vertical; devolve lista de (x, y)."""
    total = sum(i.height for i in imgs) + sum(gaps)
    y = int(round(CONTENT_CENTER - total / 2))
    y = max(CONTENT_TOP, y)
    if y + total > CONTENT_BOTTOM:
        raise ReelError("Bloco de texto alto demais para a área segura. Encurte o texto.")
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


def build_elements(scenes, style: Style, fonts: FontBank, tmp: Path, practice_label: str):
    elements = []
    white = style.text
    block_kw = dict(text_rgb=white, hi_rgb=style.accent, box_rgba=style.box_rgba,
                    padx=26, pady=16, gap=8, radius=14)
    tag_kw = dict(tracking=5, text_rgb=style.accent, box_rgba=style.box + (int(255 * 0.88),),
                  padx=22, pady=13, radius=30)
    last = scenes[-1]

    def add(name, img1x, x, y, sc, delay, pop=None):
        start = sc.start + delay
        frames = sc.frames - delay
        a = img1x.getchannel("A").getbbox() or (0, 0, img1x.width, img1x.height)
        if pop:
            path, pw, ph, cw, ch = pop
            x, y = x - pw, y - ph
            a = (a[0] + pw, a[1] + ph, a[2] + pw, a[3] + ph)
            w, h = cw, ch
        else:
            path = tmp / f"{name}.png"
            save_png(img1x, path)
            path, w, h = str(path), img1x.width, img1x.height
        elements.append(Element(name, path, x, y, w, h, start, frames,
                                fade_out=sc is not last, pop=bool(pop), ink=a))

    for sc in scenes:
        it = sc.item
        mask = highlight_mask(it["texto"], it.get("destaque"), style.numbers)
        if sc.kind == "gancho":
            img = to1x(render_block(it["texto"], mask, fonts, 96, 60, 5, CONTENT_W, **block_kw))
            (x, y), = stack_group([img], [])
            add("gancho", img, x, y, sc, 0)
        elif sc.kind == "dica":
            tag = to1x(render_tag(f"DICA {sc.index}", fonts, 30, **tag_kw))
            kw_text = str(it.get("destaque") or "").strip()
            if isinstance(it.get("destaque"), list):
                kw_text = str(it["destaque"][0]).strip() if it["destaque"] else ""
            chip_ss = None
            if kw_text:
                chip_ss = render_block(kw_text, [False] * len(kw_text), fonts, 120, 64, 2,
                                       CONTENT_W, text_rgb=style.accent_text,
                                       hi_rgb=style.accent_text, box_rgba=style.accent + (255,),
                                       padx=30, pady=18, gap=6, radius=18, one_line_min=88)
            body = to1x(render_block(it["texto"], mask, fonts, 64, 44, 4, CONTENT_W, **block_kw))
            imgs = [tag] + ([to1x(chip_ss)] if chip_ss else []) + [body]
            gaps = [18, 24] if chip_ss else [20]
            pos = stack_group(imgs, gaps)
            add(f"dica{sc.index}_tag", tag, *pos[0], sc, STAGGER[0])
            if chip_ss:
                pop = write_pop_frames(chip_ss, tmp, f"dica{sc.index}_chip")
                add(f"dica{sc.index}_chip", imgs[1], *pos[1], sc, STAGGER[1], pop=pop)
            add(f"dica{sc.index}_texto", body, *pos[-1], sc, STAGGER[2])
        elif sc.kind == "pratica":
            tag = to1x(render_tag(practice_label.upper(), fonts, 30, **tag_kw))
            body = to1x(render_block(it["texto"], mask, fonts, 78, 50, 4, CONTENT_W, **block_kw))
            pos = stack_group([tag, body], [20])
            add("pratica_tag", tag, *pos[0], sc, STAGGER[0])
            add("pratica_texto", body, *pos[1], sc, STAGGER[1])
        else:  # cta
            body = to1x(render_block(it["texto"], mask, fonts, 84, 52, 4, CONTENT_W, **block_kw))
            (x, y), = stack_group([body], [])
            add("cta", body, x, y, sc, 0)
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


def plan_backgrounds(files, scenes):
    """Distribui os fundos em ordem: cortes sempre coincidem com trocas de tela."""
    s = len(scenes)
    if not files:
        return [(None, sum(sc.frames for sc in scenes))]
    if len(files) > s:
        log(f"Aviso: {len(files)} fundos para {s} telas; usando os {s} primeiros.")
        files = files[:s]
    k = len(files)
    sizes = [s // k + (1 if i < s % k else 0) for i in range(k)]
    plan, i = [], 0
    for f, n in zip(files, sizes):
        plan.append((f, sum(sc.frames for sc in scenes[i:i + n])))
        i += n
    return plan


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


def build_ffmpeg(bg_plan, tmp: Path, chrome_png, progress, elements, total, audio, output):
    cmd = ["ffmpeg", "-hide_banner", "-y", "-loglevel", "error", "-stats"]
    fc = []
    idx = 0
    seg_labels = []
    for k, (src, nf) in enumerate(bg_plan):
        if src is None or src.suffix.lower() in IMG_EXT:
            prepped = tmp / f"bg{k:02d}.png"
            if src is None:
                make_fallback_bg(prepped)
            else:
                prep_photo(src, prepped)
            cmd += ["-i", str(prepped)]
            fc.append(f"[{idx}:v]format=yuv444p,{zoom_expr(nf)}:d={nf}:s={W}x{H}:fps={FPS},"
                      f"setsar=1,trim=end_frame={nf},settb=1/{FPS},setpts=N[bg{k}]")
        else:
            cmd += ["-stream_loop", "-1", "-t", f"{nf / FPS + 0.5:.3f}", "-i", str(src)]
            vw, vh = VID_WORK
            fc.append(f"[{idx}:v]fps={FPS},scale={vw}:{vh}:force_original_aspect_ratio=increase"
                      f":flags=bicubic,crop={vw}:{vh},setsar=1,format=yuv444p,"
                      f"{zoom_expr(nf)}:d=1:s={W}x{H}:fps={FPS},setsar=1,"
                      f"trim=end_frame={nf},settb=1/{FPS},setpts=N[bg{k}]")
        seg_labels.append(f"[bg{k}]")
        idx += 1
    if len(seg_labels) > 1:
        fc.append(f"{''.join(seg_labels)}concat=n={len(seg_labels)}:v=1:a=0,format=yuv444p[base]")
    else:
        fc.append(f"{seg_labels[0]}format=yuv444p[base]")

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
        if el.pop:
            cmd += ["-framerate", str(FPS), "-start_number", "0", "-i", el.path]
            pre = f"tpad=stop_mode=clone:stop={max(0, el.frames - POP_FRAMES)},"
            fi = CHIP_FADE_IN
        else:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t",
                    f"{(el.frames + 2) / FPS:.3f}", "-i", el.path]
            pre, fi = "", FADE_IN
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
    boxes = [("barra_superior", topbar_box, 0), ("barra_progresso", prog_box, 0)]
    for el in elements:
        l, t, r, b = el.ink
        boxes.append((el.name, (el.x + l, el.y + t, el.x + r, el.y + b), SLIDE_PX))
    for name, (l, t, r, b), slide in boxes:
        ok = (t >= SAFE_TOP and b + slide <= H - SAFE_BOTTOM
              and l >= SAFE_SIDE and r <= W - SAFE_SIDE)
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
    tips = [s for s in scenes if s.kind == "dica"]
    picks = [("gancho", scenes[0]), ("dica", tips[len(tips) // 2]), ("cta", scenes[-1])]
    shots = []
    for label, sc in picks:
        settle = STAGGER[-1] + FADE_IN + 3
        f = sc.start + min(max(settle, int(sc.frames * 0.6)), sc.frames - FADE_OUT - 2)
        out = shots_dir / f"{label}_{f / FPS:06.2f}s.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(output), "-vf",
                        f"select=eq(n\\,{f})", "-frames:v", "1", str(out)], check=True)
        shots.append(str(out))
        log(f"  frame {label}: {out}")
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
                    help="checa a saída com ffprobe e extrai 3 frames")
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
    if not bg_files:
        log("Aviso: nenhum fundo encontrado; usando degradê de reserva.")
    bg_plan = plan_backgrounds(bg_files, scenes)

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
        log(f"  {sc.start / FPS:6.2f}s - {(sc.start + sc.frames) / FPS:6.2f}s  "
            f"{label:8} {sc.item['texto']}")
    log(f"  total {total / FPS:.2f}s ({total} frames)")
    for src, nf in bg_plan:
        log(f"  fundo: {src.name if src else 'degradê'} ({nf / FPS:.2f}s)")
    if audio:
        ad = probe_duration(audio)
        if ad is not None and abs(ad - total / FPS) > 0.5:
            log(f"Aviso: o áudio tem {ad:.2f}s e o vídeo {total / FPS:.2f}s. "
                + ("O excesso será cortado." if ad > total / FPS else
                   "O final ficará em silêncio.")
                + " Ajuste 'duracao' de cada item para sincronizar.")

    tmp = Path(tempfile.mkdtemp(prefix="dicas_miami_"))
    try:
        topbar_box = make_chrome(style, fonts, str(data.get("selo", DEFAULT_SEAL)),
                                 tmp / "chrome.png")
        progress = make_progress(scenes, style, fonts, tmp / "progresso")
        elements = build_elements(scenes, style, fonts, tmp,
                                  str(data.get("rotulo_pratica", DEFAULT_PRACTICE_LABEL)))
        bad = [r for r in margin_checks(elements, topbar_box, progress[1]) if not r[1]]
        if bad:
            raise ReelError("Elemento fora da área segura: "
                            + "; ".join(f"{n} ({d})" for n, _, d in bad))
        cmd = build_ffmpeg(bg_plan, tmp, tmp / "chrome.png", progress, elements, total,
                           audio, out)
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
