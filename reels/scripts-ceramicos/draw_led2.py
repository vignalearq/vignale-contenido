"""Dibujo a lápiz sobre la toma congelada de la barra: línea de LED en perspectiva y luces que bañan los cerámicos.
compose(base_rgb_float, tau) -> rgb float. tau = segundos desde que se congela la imagen."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
SS = 2                                   # supersampling del trazo
Y0, Y1 = 300, 1100                       # zona de dibujo
P0 = np.array([20.0, 407.0]); P1 = np.array([878.0, 472.0])   # borde de arriba de la barra (un poco abajo, bajo la mesada)
ZL, ZR = 1.12, 1.0                        # profundidad relativa: izquierda lejos, derecha cerca
PENCIL = (52, 50, 46)
WARM = np.array([255, 186, 80], np.float32)

T_LINE0, T_LINE1 = 0.75, 1.75            # la línea se dibuja con "LED"
T_LED0, DT_LED = 1.85, 0.26              # luces una por una
N_LED = 8


def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3


def s_of_u(u):
    return (u / ZR) / ((1 - u) / ZL + u / ZR)


def z_of_u(u):
    return ZL + (ZR - ZL) * u


rng = np.random.default_rng(11)
OCC = 0.0
def jitter_path(a, b, n=90, amp=1.6):
    t = np.linspace(0, 1, n)
    pts = a[None] + (b - a)[None] * t[:, None]
    nrm = np.array([-(b - a)[1], (b - a)[0]]); nrm /= np.linalg.norm(nrm) + 1e-9
    walk = np.cumsum(rng.normal(0, 1, n)); walk = (walk - np.linspace(walk[0], walk[-1], n))
    walk = walk / (np.abs(walk).max() + 1e-9) * amp
    return pts + nrm[None] * walk[:, None]


def bezier(p0, p1, p2, n=40):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


LINE_A = jitter_path(P0, P1, amp=0.7)
LINE_B = jitter_path(P0 + [1.0, 1.6], P1 + [-1.5, 1.4], amp=1.2)
LEDS = []
_seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LINE_A, axis=0), axis=1))]
def on_line(s):
    return np.array([np.interp(s * _seg[-1], _seg, LINE_A[:, 0]), np.interp(s * _seg[-1], _seg, LINE_A[:, 1])])
for i in range(N_LED):
    u = (i + 0.5) / N_LED                 # equidistantes sobre la barra
    s = s_of_u(u)
    p = on_line(s)
    sc = 1 / z_of_u(u)
    w, h = 38 * sc, 150 * sc
    left = np.array([p + [-3 * sc, 9 * sc], p + [-w, h]])
    right = np.array([p + [3 * sc, 9 * sc], p + [w, h]])
    left = np.linspace(left[0], left[1], 20); right = np.linspace(right[0], right[1], 20)
    LEDS.append(dict(p=p, sc=sc, w=w, h=h, left=left, right=right))
ORDER = list(range(N_LED))   # se prenden de cerca (derecha) a lejos


def stroke(d, pts, frac, width, alpha):
    n = max(2, int(len(pts) * frac))
    if frac <= 0: return None
    seg = [tuple((q - [0, Y0]) * SS) for q in pts[:n]]
    d.line(seg, fill=PENCIL + (int(255 * alpha),), width=int(width * SS), joint='curve')
    return pts[n - 1]


def layers(tau):
    """devuelve (rgb, alpha_trazo, glow) a tamaño completo en coordenadas del cuadro de referencia"""
    glow_full = np.zeros((H, W), np.float32)
    # --- luz cálida sobre la pared (aditiva, por debajo del trazo)
    glow = np.zeros((Y1 - Y0, W), np.float32)
    gimg = Image.new('L', (W, Y1 - Y0), 0); gd = ImageDraw.Draw(gimg)
    any_on = False
    for k, i in enumerate(ORDER):
        on = ease((tau - (T_LED0 + k * DT_LED)) / 0.35)
        if on <= 0: continue
        any_on = True
        L = LEDS[i]; p = L['p'] - [0, Y0]
        poly = [tuple(p + [-4, 3]), tuple(p + [-L['w'] * 1.25, L['h'] * 1.4]), tuple(p + [L['w'] * 1.25, L['h'] * 1.4]), tuple(p + [4, 3])]
        gd.polygon(poly, fill=int(235 * on))
    if any_on:
        g = np.asarray(gimg.filter(ImageFilter.GaussianBlur(16)), np.float32) / 255
        yy = np.arange(Y1 - Y0, dtype=np.float32)[:, None]
        fall = np.clip(1 - (yy - (P0[1] - Y0)) / 380, 0, 1)
        glow = g * (0.55 + 0.45 * fall)
        pulse = 1 + 0.06 * np.sin(tau * 6.0)
        glow_full[Y0:Y1] = glow * 0.62 * pulse
    # --- trazo de lápiz
    lay = Image.new('RGBA', (W * SS, (Y1 - Y0) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fl = ease((tau - T_LINE0) / (T_LINE1 - T_LINE0))
    tip = None
    if fl > 0:
        tip = stroke(d, LINE_A, fl, 5.0, 0.95)
        stroke(d, LINE_B, max(0, fl - 0.08), 2.0, 0.45)
    # línea de LED encendida (brillo fino) cuando arrancan las luces
    led_on = ease((tau - T_LED0 + 0.15) / 0.5)
    for k, i in enumerate(ORDER):
        f = ease((tau - (T_LED0 + k * DT_LED)) / 0.45)
        if f <= 0: continue
        L = LEDS[i]
        stroke(d, L['left'], f, 2.0, 0.55)
        stroke(d, L['right'], f, 2.0, 0.55)
        # puntito de la luz
        c = (L['p'] - [0, Y0]) * SS; r = 8 * SS * min(1, f * 2)
        d.ellipse([c[0] - r, c[1] - r * 0.6, c[0] + r, c[1] + r * 0.6], fill=(255, 214, 120, int(255 * min(1, f * 2))))
    if tip is not None and fl < 1:
        c = (tip - [0, Y0]) * SS; r = 5 * SS
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=PENCIL + (255,))
    lay = lay.resize((W, Y1 - Y0), Image.LANCZOS)
    a = np.asarray(lay, np.float32)
    rgb = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    rgb[Y0:Y1] = a[..., :3]; al[Y0:Y1] = a[..., 3] / 255
    if led_on > 0:
        halo = np.asarray(lay.getchannel('A').filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
        glow_full[Y0:Y1] = np.maximum(glow_full[Y0:Y1], halo * 0.5 * led_on)
    return rgb, al, glow_full


import cv2
def person_mask(frame):
    g = cv2.cvtColor(frame.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    dark = (g < 200).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
    keep = np.zeros_like(dark)
    for i in range(1, n):
        if st[i, 4] > 30000 and st[i, 1] > 380: keep[lab == i] = 1
    keep = cv2.dilate(keep, np.ones((7, 7), np.uint8))
    return cv2.GaussianBlur(keep.astype(np.float32), (9, 9), 0)


def compose_live(frame, tau, Hm):
    rgb, al, glow = layers(tau)
    Hm = np.array(Hm, np.float64)
    rgb = cv2.warpPerspective(rgb, Hm, (W, H)); al = cv2.warpPerspective(al, Hm, (W, H)); glow = cv2.warpPerspective(glow, Hm, (W, H))
    occ = person_mask(frame)
    # la línea de arriba no se tapa (está sobre el borde); el resto queda detrás de la persona
    al = al * (1 - occ); glow = glow * (1 - occ)
    out = frame.astype(np.float32)
    out = out + (WARM - out) * glow[..., None]
    out = out * (1 - al[..., None]) + rgb * al[..., None]
    return out
