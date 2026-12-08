"""Reel 'Llegaron los cerámicos' (Monte Hermoso) — Arquitectura Vignale. Borrador 1.
Intro (abro la caja) -> camino con las escamas -> barra + junta blanca (sin las 2 primeras 'nos tiene que llegar')
-> cocina alto tránsito / el que mostramos -> llegando a Tommy y la clienta -> Juli a cámara -> humo a verde + VA.
Carpeta: b/ = clips SDR graduados 1080x1920, a/ = audios con voz realzada.
"""
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = 'fonts/'
ARCH8 = FD + 'fontsource-archivo-5.3.0/package/files/archivo-latin-800-normal.woff2'
ARCH6 = FD + 'fontsource-archivo-5.3.0/package/files/archivo-latin-600-normal.woff2'
ITAL = FD + 'fontsource-italiana-5.3.0/package/files/italiana-latin-400-normal.woff2'
WHITE = (244, 242, 236)
fCap = ImageFont.truetype(ARCH8, 66)
fKey = ImageFont.truetype(ITAL, 112)
fBig = ImageFont.truetype(ARCH8, 120)
fLab = ImageFont.truetype(ARCH6, 34)
fTit = ImageFont.truetype(ARCH8, 128)


def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_in(x):
    x = min(max(x, 0.0), 1.0); return x ** 3
def back(x):
    x = min(max(x, 0.0), 1.0); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------- montaje ----------------
SEG = [('IMG_0601', 0.30, 5.20, 'walk', 0.0),       # intro: me acerco con los cerámicos + logo (Superstition)
       ('IMG_0599', 0.40, 4.60, 'intro', 0.35),
       ('IMG_0600', 0.00, 3.05, 'talk', 1.0),
       ('IMG_0600', 3.45, 15.94, 'talk', 1.0),      # sin cortar: "blanca" mirando a Gian ... la mesada de Piedra Noble, la barra
       ('IMG_0600', 20.20, 28.45, 'talk', 1.0),     # que viene con una LED acá ... toda esa zona
       ('IMG_0602', 0.00, 3.92, 'talk', 1.0),
       ('IMG_0602', 9.25, 13.75, 'talk', 1.0),
       ('IMG_0590', 0.60, 5.30, 'end', 0.0),        # sin el audio original: música
       ('IMG_0597', 0.20, 3.70, 'end', 0.0)]
SOFF = []; acc = 0
for c, a_, b_, m, g in SEG:
    SOFF.append(acc); acc += b_ - a_
T_REM = 1e9                 # el humo arranca 0,9 s antes del final de Juli
REM_LEN = 3.6
TOTAL = acc + REM_LEN - 0.9 + 0.9
HOLD = 2.3
TOTAL = acc + HOLD


def OUT(clip, t):
    for (c, s_, e_, m, g), o in zip(SEG, SOFF):
        if c == clip and s_ - 0.06 <= t <= e_ + 0.06: return o + (t - s_)
    raise ValueError((clip, t))


V = [(SOFF[i], SOFF[i] + e_ - s_, c, s_, m) for i, (c, s_, e_, m, g) in enumerate(SEG)]
def ov(clip, ss, t0, t1, mode='broll'): V.append((t0, t1, clip, ss, mode))
# tomas superpuestas (del mismo video de la barra, más cerca) para que no se vea el tatuaje


def piece_at(t):
    best = None
    for p in V:
        if p[0] <= t < p[1] and (best is None or p[4] == 'walk_ov'): best = p
    return best

# ---------------- subtítulos ----------------
def L(clip, s):
    return [(tok.rsplit('@', 1)[0], OUT(clip, float(tok.rsplit('@', 1)[1]))) for tok in s.split()]
RAW = [L('IMG_0600', s) for s in [
    "ESTE@0.06 CERÁMICO*@0.54", "ES@0.96 PARA@1.18 LA@1.32 BARRA*@2.46",
    "ESTO@3.60 LO@4.78 HACEMOS@5.12", "CON@5.36 JUNTA@5.72 BLANCA*@6.42",
    "CON@11.12 ESTO@11.20 VAMOS@11.30 A@11.44 TENER@11.52 REVESTIDO*@11.60",
    "ACÁ@12.32 DESPUÉS@12.40 NOS@12.62 TIENE@12.76 QUE@12.98 LLEGAR@13.10", "LA@13.28 MESADA*@13.62",
    "QUE@14.36 ES@14.40 DE@14.52 PIEDRA*@14.56 NOBLE*@15.08", "LA@15.42 BARRA*@15.52",
    "QUE@20.28 VIENE@20.88 CON@21.06 UNA@21.22 LED*@21.36 ACÁ@21.84",
    "TODO@22.66 ESTO@22.96 REVESTIDO*@23.56", "HASTA@24.58 ARRIBA!@25.84", "TODA@27.00 ESA@27.24 ZONA*@27.40"]]
RAW += [L('IMG_0602', s) for s in [
    "ES@0.02 DE@0.40 ALTO*@0.56 TRÁNSITO*@0.80", "PARA@1.32 LA@1.72 ZONA@2.22 DE@2.52 LA@2.82 COCINA*@3.22",
    "Y@9.35 ESTE@9.55", "LO@11.00 VAMOS@11.40 A@11.62 MOSTRAR@11.72", "PARA@11.98 EL@12.78 BAÑO*@13.14"]]
RAW.sort(key=lambda c: c[0][1])
END_HOLD = 0.65
chunks = []
for ln in RAW:
    chunks.append([(w.rstrip('*!'), tt, 'key' if w.endswith('*') else ('big' if w.endswith('!') else 'cap')) for w, tt in ln])
cuts = [SOFF[i] for i in range(1, len(SOFF)) if SEG[i][0] != SEG[i - 1][0]] + [T_REM]
spans = []
for i, ch in enumerate(chunks):
    st = ch[0][1] - 0.04
    en = ch[-1][1] + END_HOLD + 0.25
    if i + 1 < len(chunks): en = min(en, chunks[i + 1][0][1] - 0.04)
    for c in cuts:
        if st < c - 0.05 < en: en = c
    spans.append((st, en))


def font_for(kind):
    return fKey if kind == 'key' else (fBig if kind == 'big' else fCap)


def layout(words):
    SP = 22; MAXW = 900
    lines = [[]]; lw = 0
    for w, t, k in words:
        ww = font_for(k).getlength(w)
        if lines[-1] and lw + SP + ww > MAXW:
            lines.append([]); lw = 0
        lines[-1].append((w, t, k, ww)); lw += (SP if lw else 0) + ww
    out = []
    LH = [max(118 if k == 'big' else (96 if k == 'key' else 78) for *_, k, _ in ln) for ln in lines]
    y = 1235 - sum(LH) / 2
    for ln, lh in zip(lines, LH):
        y += lh
        width = sum(x[3] for x in ln) + SP * (len(ln) - 1)
        x = (W - width) / 2
        for w, t, k, ww in ln:
            out.append((w, t, k, x, y - 12)); x += ww + SP
    return out
LAY = [layout(c) for c in chunks]


def draw_caps(layer, t):
    for (st, en), lay in zip(spans, LAY):
        if not (st <= t < en): continue
        fade_out = 1 - ease((t - (en - 0.10)) / 0.10) if t > en - 0.10 else 1
        for w, tw, k, x, y in lay:
            p = (t - tw) / 0.16
            if p <= 0: continue
            a = ease(p) * fade_out
            f = font_for(k)
            dy = (1 - ease(p)) * 26
            if k == 'big':
                sc = back(p)
                tmp = Image.new('RGBA', (int(f.getlength(w)) + 40, 200), (0, 0, 0, 0))
                ImageDraw.Draw(tmp).text((20, 160), w, font=f, fill=WHITE + (int(255 * a),), anchor='ls')
                s = max(0.2, 0.55 + 0.45 * sc)
                tmp = tmp.resize((max(1, int(tmp.width * s)), max(1, int(tmp.height * s))), Image.BICUBIC)
                cx = x + f.getlength(w) / 2
                layer.alpha_composite(tmp, (int(cx - tmp.width / 2), int(y - 160 * s + dy)))
            else:
                ImageDraw.Draw(layer).text((x, y + dy), w, font=f, fill=WHITE + (int(255 * a),), anchor='ls')


def tracked(layer, text, font, cy, alpha, track=8.0):
    ws = [font.getlength(c) for c in text]
    x = (W - (sum(ws) + track * (len(text) - 1))) / 2
    d = ImageDraw.Draw(layer)
    for c, w in zip(text, ws):
        d.text((x, cy), c, font=font, fill=WHITE + (int(255 * alpha),), anchor='lm'); x += w + track


def rising(layer, text, font, baseline, p, alpha):
    if p <= 0: return
    if font.getlength(text) > 960:
        font = ImageFont.truetype(font.path, int(font.size * 960 / font.getlength(text)))
    tmp = Image.new('RGBA', (W, 300), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((W / 2, 230 + (1 - ease(p)) * 230), text, font=font,
                             fill=WHITE + (int(255 * alpha * min(1, p * 1.6)),), anchor='ms')
    layer.alpha_composite(tmp, (0, int(baseline - 230)))


T_TIT0, T_TIT1 = SOFF[1] + 0.45, SOFF[2] - 0.1
def draw_title(layer, t):
    if t < T_TIT0 or t > T_TIT1 + 0.05: return 0.0
    a = 1 - ease((t - (T_TIT1 - 0.25)) / 0.25)
    pl = ease((t - T_TIT0) / 0.45)
    tmp = Image.new('RGBA', (W, 80), (0, 0, 0, 0))
    tracked(tmp, 'MONTE HERMOSO', fLab, 40, a * pl, 9.0)
    layer.alpha_composite(tmp, (0, int(1140 + (1 - pl) * 25)))
    for i, ln in enumerate(['LLEGARON', 'LOS CERÁMICOS']):
        rising(layer, ln, fTit, 1180 + 175 + i * 140, (t - T_TIT0 - 0.1 - i * 0.16) / 0.55, a)
    return a

# ---------------- logo VA ----------------
rem = np.asarray(Image.open('b/rem_last.png').convert('RGB'), np.float32)
REM_BG = np.array([50, 53, 45], np.float32)
gray = rem.mean(2)
REM_MASK = np.clip((gray - 58) / (235 - 58), 0, 1)
_m = gray[690:990]
_cols = np.where((_m > 110).any(0))[0]
mark = _m[:, max(0, _cols.min() - 12):_cols.max() + 13]
alpha = np.clip((mark - 60) / (240 - 60), 0, 1)
ys, xs = np.where(alpha > 0.1)
alpha = np.pad(alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 6)
logo = Image.new('RGBA', (alpha.shape[1], alpha.shape[0]), WHITE + (0,))
logo.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)))
LOGO_BIG = logo.resize((int(logo.width * 150 / logo.height), 150), Image.LANCZOS)
logo = logo.resize((int(logo.width * 78 / logo.height), 78), Image.LANCZOS)

# ---------------- logo intro (línea que se abre) ----------------
LY = 1006 - 80
_MK = np.roll(REM_MASK, -80, 0)
_rows = np.arange(H)[:, None]
MARK = np.where(_rows < LY, _MK, 0).astype(np.float32)
TEXT = np.where(_rows >= LY, _MK, 0).astype(np.float32)
def logo_intro(rgb, t):
    tl = t - 0.2
    if tl <= 0: return rgb
    fo = 1 - ease((t - (T0C - 0.5)) / 0.35)
    if fo <= 0: return rgb
    out = rgb
    # línea
    lw = 600 * ease(tl / 0.45) * (1 - ease((tl - 1.3) / 0.5) * 0.0)
    la = (1 - ease((tl - 1.2) / 0.5)) * fo
    if lw > 2 and la > 0:
        x0, x1 = int(540 - lw / 2), int(540 + lw / 2)
        out[LY - 1:LY + 2, x0:x1] = out[LY - 1:LY + 2, x0:x1] * (1 - la) + np.array(WHITE, np.float32) * la
    # logo sube desde la línea
    om = (1 - ease((tl - 0.3) / 0.6)) * 300
    m = np.roll(MARK, int(om), 0); m[LY:] = 0
    # texto baja desde la línea, con fundido
    ot = (1 - ease((tl - 0.5) / 0.6)) * 110
    tx = np.roll(TEXT, -int(ot), 0); tx[:LY] = 0
    tx = tx * ease((tl - 0.5) / 0.5)
    a_ = np.clip(m + tx, 0, 1)[..., None] * fo
    return out * (1 - a_) + np.array(WHITE, np.float32) * a_
# ---------------- humo ----------------
rng = np.random.default_rng(5)
def fbm(seed, shape=(H // 8, W // 8)):
    r = np.random.default_rng(seed); acc = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(5):
        s = 2 ** (o + 2)
        n = r.random((s * 2, max(2, int(s * 2 * W / H)))).astype(np.float32)
        acc += amp * np.asarray(Image.fromarray(n).resize((shape[1], shape[0]), Image.BICUBIC)); tot += amp; amp *= 0.55
    return acc / tot
N1, N2 = fbm(1), fbm(2)
def smoke(t, seed_mix=0.0):
    """campo de humo que se mueve hacia arriba, 0..1, a resolución completa"""
    sh = int(t * 60) % N1.shape[0]
    a = np.roll(N1, -sh, 0) * 0.6 + np.roll(N2, -int(sh * 1.7) % N2.shape[0], 0) * 0.4
    a = (a - a.min()) / (a.max() - a.min() + 1e-6)
    return np.asarray(Image.fromarray(a).resize((W, H), Image.BICUBIC))
yy = np.arange(H, dtype=np.float32)[:, None]
xx = np.arange(W, dtype=np.float32)[None, :]
RAD = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - 920) / H) ** 2)
GREEN_VIG = (1 - 0.35 * np.clip(RAD * 1.6, 0, 1))[..., None]


def remate(t_rel, prev):
    """t_rel desde el inicio del humo. 0-0.9: el humo verde tapa la toma; 0.9+: aparece VA + texto como humo."""
    sm = smoke(t_rel)
    bg = REM_BG * GREEN_VIG
    if t_rel < 0.9:
        k = t_rel / 0.9
        thr = 1.15 - 1.4 * ease(k)               # el humo avanza
        m = np.clip((sm - thr) * 4.0 + (1 - RAD) * k * 0.6, 0, 1)[..., None]
        m = np.clip(m + ease_in(k) * 0.4, 0, 1)
        out = prev * (1 - m) + bg * m
        # bruma clara en el borde del humo
        edge = np.clip(1 - np.abs((sm - thr) * 6), 0, 1)[..., None] * 0.35 * (1 - k)
        return out + (np.array([230, 228, 220], np.float32) - out) * edge
    k = (t_rel - 0.9) / 1.4
    thr = 1.05 - 1.3 * ease(k)
    rev = np.clip((sm - thr) * 3.5, 0, 1) * ease(k * 1.2)
    a = REM_MASK * rev
    blur = 8 * (1 - ease(k))
    if blur > 0.5:
        a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    a = a[..., None]
    # un velo de humo que se disipa
    veil = np.clip((sm - 0.55) * 1.5, 0, 1)[..., None] * 0.18 * (1 - ease(k))
    out = bg * (1 - a) + np.array(WHITE, np.float32) * a
    return out + (np.array([200, 205, 195], np.float32) - out) * veil

# ---------------- encuadres ----------------
def view(img, z, cx, ytop=None, cy=None):
    """zoom z; centrado en cx (0..1); con ytop (0..1) fija el borde de arriba"""
    if z <= 1.001: return img
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2, 0), W - cw)
    y0 = ytop * H if ytop is not None else cy * H - ch / 2
    y0 = min(max(y0, 0), H - ch)
    return img.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)


punch = []
for ch in chunks:
    for w, tt, k in ch:
        if k in ('key', 'big'): punch.append(tt); break
def zoom_at(t):
    z = 1.0
    for i, tp in enumerate(punch):
        if tp - 0.02 <= t:
            nxt = punch[i + 1] if i + 1 < len(punch) else 1e9
            if t < nxt:
                amt = 0.05 if i % 2 == 0 else 0.035
                z = 1 + amt * ease((t - tp) / 0.18) * (1 - ease((t - tp - 1.4) / 0.6))
    return z


BEAT = 0.6125
INTRO_CROPS = {1: (2.0, 0.76, 0.2), 3: (2.4, 0.58, 0.45), 5: (2.2, 0.61, 0.5)}
def glitch(arr, k, seed):
    r = np.random.default_rng(seed)
    out = arr.copy()
    sh = int(14 * k)
    out[..., 0] = np.roll(arr[..., 0], sh, 1); out[..., 2] = np.roll(arr[..., 2], -sh, 1)
    for _ in range(7):
        y0 = int(r.integers(0, H - 40)); hh = int(r.integers(12, 120)); dx = int(r.integers(-90, 90) * k)
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], dx, 1)
    out = out * (1 - 0.18 * k) + 255 * 0.18 * k * (r.random() > 0.5)
    return out
T_CLOSE = OUT('IMG_0600', 24.45)   # desde acá el plano ya es cerrado (sin piernas)
def frame_view(img, clip, mode, t, t0, t1, src_t):
    zk = zoom_at(t)
    if mode == 'intro':
        return view(img, 1.04 + 0.06 * (t - t0) / (t1 - t0), 0.5, cy=0.5)
    if mode in ('walk', 'walk_ov'):
        bi = int(t / BEAT)
        if bi in INTRO_CROPS:
            z, cx_, cy_ = INTRO_CROPS[bi]
            z *= 1 + 0.06 * ((t - bi * BEAT) / BEAT)
            return view(img, z, cx_, cy=cy_)
        return view(img, 1.0 + 0.05 * (t - t0) / (t1 - t0), 0.5, cy=0.45)
    if mode == 'broll_close':
        return view(img, 1.04 + 0.06 * (t - t0) / (t1 - t0), 0.5, cy=0.45)
    if mode == 'broll_box':
        return view(img, 1.12 + 0.06 * (t - t0) / (t1 - t0), 0.5, cy=0.45)
    if mode == 'broll_zoom':
        return view(img, 1.6 + 0.05 * (t - t0) / (t1 - t0), 0.66, cy=0.46)
    if clip == 'IMG_0600':
        return view(img, zk, 0.5, cy=0.42)                   # plano completo, solo el zoom leve de las palabras clave
    if clip == 'IMG_0602':
        return view(img, 1.35 * zk, 0.5, ytop=0.02)
    if clip == 'IMG_0590':
        return view(img, 1.03 + 0.05 * (t - t0) / (t1 - t0), 0.5, cy=0.45)
    if clip == 'IMG_0597':
        return view(img, 1.0 + 0.10 * ease((t - t0) / (t1 - t0)), 0.5, cy=0.42)
    return img


class Src:
    def __init__(self, clip):
        self.path = f'b/{clip}.mp4'; self.p = None; self.pos = None; self.last = None
    def get(self, ts):
        fidx = int(round(ts * FPS))
        if self.p is None or self.pos is None or fidx < self.pos or fidx > self.pos + 3:
            if self.p: self.p.kill()
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{fidx / FPS:.4f}', '-i', self.path,
                                       '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            self.pos = fidx - 1
        while self.pos < fidx:
            raw = self.p.stdout.read(W * H * 3); self.pos += 1
            if len(raw) == W * H * 3: self.last = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        return self.last
SRCS = {}
def frame_of(clip, ts, key=None):
    key = key or clip
    if key not in SRCS: SRCS[key] = Src(clip)
    return SRCS[key].get(ts)

# degradés
yv = np.arange(H, dtype=np.float32)
band = np.exp(-((yv - 1215) / 260) ** 2) * 0.42
top = np.clip(1 - yv / 900, 0, 1) ** 1.3 * 0.45
SHADE = np.clip(band + top, 0, 0.6)[:, None, None]
BOT = (np.clip((yv - 1250) / 500, 0, 1) ** 1.4 * 0.55)[:, None, None]
TSH = (np.exp(-((yv - 1330) / 230) ** 2) * 0.45)[:, None, None]

T1 = SOFF[2]
T0C = SOFF[1]
import draw_led2, json
HOMS = json.load(open('homs4.json'))
FZ0, FZ1 = OUT('IMG_0600', 20.20), OUT('IMG_0600', 24.45)
FREEZE = np.asarray(Image.open('freeze.png').convert('RGB'), np.float32)
STRIPS = 6
enc = subprocess.Popen(['true'] if __import__('os').environ.get('SKIPV') else ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'out/video.mp4'],
                       stdin=subprocess.PIPE)
import os
NF = 0 if os.environ.get('SKIPV') else int(round(TOTAL * FPS))
last_prev = None
for fi in range(NF):
    t = fi / FPS
    if t >= T_REM + 0.9:
        rgb = remate(t - T_REM, last_prev)
        enc.stdin.write(np.clip(rgb, 0, 255).astype(np.uint8).tobytes()); continue
    pc = piece_at(min(t, acc - 1e-3))
    t0, t1, clip, ss, mode = pc
    if t >= acc: t_src = acc - 1e-3
    else: t_src = t
    src_t = ss + (t_src - t0)
    if clip == 'IMG_0600' and mode == 'talk' and FZ0 <= t < FZ1:
        fr = frame_of(clip, src_t)
        hi = min(len(HOMS) - 1, max(0, int(round((src_t - 20.20) * FPS))))
        comp = draw_led2.compose_live(fr, t - FZ0, HOMS[hi])
        img = frame_view(Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8)), clip, mode, t, t0, t1, src_t)
    else:
        fr = frame_of(clip, src_t, key=clip + ('_b' if mode.startswith('broll') else ''))
        img = frame_view(Image.fromarray(fr), clip, mode, t, t0, t1, src_t)
    # transiciones con zoom: 0599->0601 y 0601->0600 (a través de las escamas)
    for cut, cxy in ((T0C, (0.5, 0.42)), (T1, (0.5, 0.5))):
        if cut - 0.28 <= t < cut:
            k = ease_in(1 - (cut - t) / 0.28)
            img = view(img, 1 + 1.3 * k, cxy[0], cy=cxy[1]).filter(ImageFilter.GaussianBlur(14 * k))
        elif cut <= t < cut + 0.3:
            k = 1 - ease((t - cut) / 0.3)
            img = view(img, 1 + 1.1 * k, 0.5, cy=0.45).filter(ImageFilter.GaussianBlur(12 * k))
    arr = np.asarray(img, np.float32)
    if mode != 'intro' or True:
        arr = arr * (1 - SHADE)
    if t >= SOFF[-1]:
        arr = arr * (1 - BOT * ease((t - SOFF[-1]) / 0.4))
    if T_TIT0 - 0.45 <= t < T_TIT1 + 0.1:
        arr = arr * (1 - TSH * (1 - ease((t - (T_TIT1 - 0.25)) / 0.3)))
    # destellos cálidos en los cortes con zoom
    for cut in (T0C, T1):
        d = abs(t - cut)
        if d < 0.18:
            f = (1 - d / 0.18) ** 2 * 0.5
            arr = arr * (1 - f) + np.array([255, 214, 160], np.float32) * f
    # apertura en franjas
    if t < T0C:
        for bb in range(1, 8):
            dd = t - bb * BEAT
            if 0 <= dd < 0.14:
                arr = glitch(arr, 1 - dd / 0.14, bb * 31 + int(dd * 100))
        dk = 0.38 * (1 - ease((t - (T0C - 0.5)) / 0.4))
        arr = arr * (1 - dk) * min(1.0, 0.25 + t / 0.25)
    if False:
        sw = W / STRIPS
        for k in range(STRIPS):
            p = ease((t - 0.06 * k) / 0.55); hgt = int(H * (1 - p))
            if hgt <= 0: continue
            x0, x1 = int(k * sw), int((k + 1) * sw) + 1
            if k % 2 == 0: arr[:hgt, x0:x1] = 0
            else: arr[H - hgt:, x0:x1] = 0
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_title(lay, t)
    draw_caps(lay, t)
    TJ = SOFF[-1]
    la = min(1.0, max(0.0, (t - T0C - 0.5) / 0.4)) * (1 - ease((t - TJ) / 0.3))
    if la > 0:
        lg = logo.copy(); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * la * 0.95)))
        lay.alpha_composite(lg, (W - lg.width - 64, 230))
    TG = acc - 0.15                     # el verde arranca cuando termina la toma de Juli
    img.alpha_composite(lay)
    if t >= TG:
        kg = ease((t - TG) / 1.5)
        rgbg = np.asarray(img.convert('RGB'), np.float32)
        bl = Image.fromarray(rgbg.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2 + 28 * kg))
        bg = REM_BG * GREEN_VIG
        rgbg = np.asarray(bl, np.float32) * (1 - kg) + bg * kg
        img = Image.fromarray(np.clip(rgbg, 0, 255).astype(np.uint8)).convert('RGBA')
    if t >= TJ + 0.25:
        pb = ease((t - TJ - 0.25) / 0.6)
        kg = ease((t - TG) / 1.6) if t >= TG else 0.0
        hgt = int(150 + 200 * kg)
        lb = LOGO_BIG.resize((int(LOGO_BIG.width * hgt / 150), hgt), Image.LANCZOS)
        lb.putalpha(lb.getchannel('A').point(lambda v: int(v * pb)))
        cy = 1500 + (1 - pb) * 30 + (860 - 1500) * kg
        img.alpha_composite(lb, (int(W / 2 - lb.width / 2), int(cy)))
    rgb = np.asarray(img.convert('RGB'), np.float32)
    if t < T0C:
        rgb = logo_intro(rgb, t)
    if t >= T_REM:
        last_prev = rgb
        rgb = remate(t - T_REM, rgb)
    enc.stdin.write(np.clip(rgb, 0, 255).astype(np.uint8).tobytes())
    if fi % 150 == 0: print(f'{t:.1f}/{TOTAL:.1f}', flush=True)
for s_ in SRCS.values():
    if s_.p: s_.p.kill()
enc.stdin.close(); enc.wait()

# ---------------- audio ----------------
SR = 48000
def load(path, ss=0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(dur)] if dur else []) + ['-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
mix = np.zeros((int(TOTAL * SR) + SR, 2), np.float32)
def put(x, t0, g=1.0):
    i = int(t0 * SR); n = min(len(x), len(mix) - i); mix[i:i + n] += x[:n] * g
def fade(x, a=0.02, b=0.03):
    n1, n2 = int(a * SR), int(b * SR)
    x[:n1] *= np.linspace(0, 1, n1)[:, None]; x[-n2:] *= np.linspace(1, 0, n2)[:, None]; return x
for (c, s_, e_, m, g), o in zip(SEG, SOFF):
    src = f'a/{c}_voz.wav' if m == 'talk' else f'a/{c}.wav'
    x = load(src, s_, e_ - s_)
    put(fade(x, 0.02, 0.025 if m == 'talk' else 0.25), o, g)
def whoosh(dur=0.5, gain=0.18):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X *= 1 / np.sqrt(np.maximum(f, 40)); x = np.fft.irfft(X, n)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2; x = x / np.abs(x).max() * env * gain
    return np.stack([x, x], 1).astype(np.float32)
put(whoosh(), T1 - 0.3)
SONG_SS = 10.98
mus = load('/mnt/user-data/uploads/87d66e79-Stevie_Wonder_Superstition.mp3', SONG_SS, TOTAL + 0.5)
tt = np.arange(len(mus)) / SR
TEND = SOFF[-2]
gm = np.interp(tt, [0, T0C - 0.3, T0C + 0.6, T0C + 4.0, SOFF[2] - 0.1, SOFF[2] + 0.4, TEND - 0.4, TEND + 0.3, TOTAL - 0.25, TOTAL],
               [1.0, 1.0, 0.55, 0.55, 0.55, 0.2, 0.2, 1.25, 1.25, 0.0]).astype(np.float32)
nomus = mix.copy()
put(mus * gm[:, None] * 0.9, 0)
mix = mix[:int(TOTAL * SR)]
mix.tofile('out/mix.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'out/mix.f32',
                '-af', 'loudnorm=I=-14:TP=-1.2,alimiter=limit=0.89', '-ar', str(SR), '-c:a', 'pcm_s16le', 'out/mix.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/video.mp4', '-i', 'out/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-shortest', '-movflags', '+faststart', 'out/reel-llegaron-los-ceramicos.mp4'], check=True)
nm = nomus[:int(TOTAL * SR)]; nm.tofile('out/mix_nm.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'out/mix_nm.f32',
                '-af', 'loudnorm=I=-14:TP=-1.2,alimiter=limit=0.89', '-ar', str(SR), '-c:a', 'pcm_s16le', 'out/mix_nm.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/video.mp4', '-i', 'out/mix_nm.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-shortest', '-movflags', '+faststart', 'out/reel-llegaron-los-ceramicos-SIN-MUSICA.mp4'], check=True)
print('ok', TOTAL)
