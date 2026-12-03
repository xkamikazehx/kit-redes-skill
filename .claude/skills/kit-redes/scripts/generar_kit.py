#!/usr/bin/env python3
"""
Genera un kit de imágenes de marca para redes sociales.

Uso:
    python generar_kit.py config.json

Crea <salida>/<marca>/<red>/*.png, un LEEME.txt, una vista_previa.png
y un ZIP con todo, listo para descargar.

Requisito: Pillow  (pip install pillow)
"""
import json
import math
import random
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
except ImportError:
    sys.exit("Falta Pillow. Instálalo con:  pip install pillow")

AQUI = Path(__file__).resolve().parent
MEDIDAS = json.loads((AQUI.parent / "references" / "medidas.json").read_text(encoding="utf-8"))

# --------------------------------------------------------------------------- utilidades

FUENTES_BOLD = [
    # Windows
    "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf",
    # macOS
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]
FUENTES_NORMAL = [
    "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]
_cache_fuentes = {}


def fuente(tam, negrita=True, propia=None):
    clave = (tam, negrita, propia)
    if clave in _cache_fuentes:
        return _cache_fuentes[clave]
    candidatas = ([propia] if propia else []) + (FUENTES_BOLD if negrita else FUENTES_NORMAL)
    for ruta in candidatas:
        try:
            f = ImageFont.truetype(ruta, tam)
            _cache_fuentes[clave] = f
            return f
        except (OSError, TypeError):
            continue
    f = ImageFont.load_default(size=tam)
    _cache_fuentes[clave] = f
    return f


def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t or "marca"


def iniciales(marca):
    partes = [p for p in re.split(r"\s+", marca.strip()) if p]
    if not partes:
        return "?"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[1][0]).upper()


def mezclar(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def luminancia(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ancho_texto(draw, texto, f):
    x0, _, x1, _ = draw.textbbox((0, 0), texto, font=f)
    return x1 - x0


def fuente_que_cabe(draw, texto, ancho_max, tam_max, cfg, negrita=True, tam_min=10):
    tam = tam_max
    while tam > tam_min:
        f = fuente(tam, negrita, cfg.get("fuente"))
        if ancho_texto(draw, texto, f) <= ancho_max:
            return f
        tam = int(tam * 0.92)
    return fuente(tam_min, negrita, cfg.get("fuente"))


def texto_centrado(img, texto, cx, cy, f, color, sombra=True):
    """Dibuja texto centrado en (cx, cy) con una sombra suave para que se lea sobre cualquier fondo."""
    d = ImageDraw.Draw(img)
    if sombra:
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        off = max(2, f.size // 25)
        dc.text((cx + off, cy + off), texto, font=f, fill=(0, 0, 0, 110), anchor="mm")
        capa = capa.filter(ImageFilter.GaussianBlur(max(1, f.size // 18)))
        img.alpha_composite(capa)
    d.text((cx, cy), texto, font=f, fill=color, anchor="mm")


def texto_izq(img, texto, x, cy, f, color, sombra=True):
    d = ImageDraw.Draw(img)
    if sombra:
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        off = max(2, f.size // 25)
        dc.text((x + off, cy + off), texto, font=f, fill=(0, 0, 0, 110), anchor="lm")
        capa = capa.filter(ImageFilter.GaussianBlur(max(1, f.size // 18)))
        img.alpha_composite(capa)
    d.text((x, cy), texto, font=f, fill=color, anchor="lm")


# --------------------------------------------------------------------------- piezas base

def fondo(w, h, cfg):
    c1, c2 = cfg["_c1"], cfg["_c2"]
    estilo = cfg.get("estilo", "degradado")
    if estilo == "solido":
        return Image.new("RGBA", (w, h), c1 + (255,))

    # degradado diagonal
    base = Image.new("RGBA", (w, h))
    pequeño = Image.new("RGB", (256, 256))
    px = pequeño.load()
    for y in range(256):
        for x in range(256):
            px[x, y] = mezclar(c1, c2, (x + y) / 510)
    base = pequeño.resize((w, h), Image.BICUBIC).convert("RGBA")

    if estilo == "geometrico":
        rnd = random.Random(cfg["marca"])
        capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        lado = max(w, h)
        for _ in range(9):
            r = int(lado * rnd.uniform(0.08, 0.35))
            x, y = rnd.uniform(-0.1, 1.1) * w, rnd.uniform(-0.1, 1.1) * h
            blanco = rnd.random() < 0.5
            alfa = rnd.randint(18, 40)
            color = (255, 255, 255, alfa) if blanco else (0, 0, 0, alfa)
            dc.ellipse([x - r, y - r, x + r, y + r], fill=color)
        capa = capa.filter(ImageFilter.GaussianBlur(lado // 200))
        base.alpha_composite(capa)
    return base


def cargar_imagen(ruta):
    if not ruta:
        return None
    p = Path(ruta).expanduser()
    if not p.exists():
        print(f"  Aviso: no encuentro {p}, sigo sin ella.")
        return None
    return ImageOps.exif_transpose(Image.open(p)).convert("RGBA")


def emblema(tam, cfg, fondo_circulo=True):
    """Logo del usuario o, si no hay, un círculo con las iniciales."""
    img = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    logo = cfg.get("_logo")
    if logo is not None:
        l = logo.copy()
        l.thumbnail((tam, tam), Image.LANCZOS)
        img.alpha_composite(l, ((tam - l.width) // 2, (tam - l.height) // 2))
        return img
    d = ImageDraw.Draw(img)
    if fondo_circulo:
        d.ellipse([0, 0, tam - 1, tam - 1], fill=cfg["_ct"] + (255,))
        color = cfg["_c1"]
    else:
        color = cfg["_ct"]
    f = fuente_que_cabe(d, cfg["_ini"], int(tam * 0.62), int(tam * 0.5), cfg)
    d.text((tam / 2, tam / 2), cfg["_ini"], font=f, fill=color, anchor="mm")
    return img


# --------------------------------------------------------------------------- tipos de imagen

def hacer_perfil(w, h, cfg, **_):
    foto = cfg.get("_foto")
    if foto is not None:
        return ImageOps.fit(foto, (w, h), Image.LANCZOS, centering=(0.5, 0.4))
    img = fondo(w, h, cfg)
    # Las redes recortan en círculo: el contenido va dentro del 70 % central.
    if cfg.get("_logo") is not None:
        e = emblema(int(w * 0.62), cfg)
        img.alpha_composite(e, ((w - e.width) // 2, (h - e.height) // 2))
    else:
        d = ImageDraw.Draw(img)
        f = fuente_que_cabe(d, cfg["_ini"], int(w * 0.55), int(h * 0.42), cfg)
        texto_centrado(img, cfg["_ini"], w / 2, h / 2, f, cfg["_ct"])
    return img


def hacer_banner(w, h, cfg, zona_segura=None, **_):
    img = fondo(w, h, cfg)
    sw, sh = zona_segura or (int(w * 0.7), int(h * 0.6))
    x0, y0 = (w - sw) // 2, (h - sh) // 2
    d = ImageDraw.Draw(img)

    lineas = [(cfg["marca"], 1.0, True)]
    if cfg.get("eslogan"):
        lineas.append((cfg["eslogan"], 0.42, False))
    if cfg.get("usuario"):
        lineas.append((cfg["usuario"], 0.32, True))

    tam_emb = int(sh * 0.78)
    hay_emb = cfg.get("_logo") is not None
    ancho_txt = sw - (tam_emb + int(sh * 0.15) if hay_emb else 0)

    # La marca ocupa como mucho ~40 % del alto de la zona segura.
    f_marca = fuente_que_cabe(d, cfg["marca"], ancho_txt, int(sh * 0.40), cfg)
    fuentes = []
    for texto, escala, negrita in lineas:
        if escala == 1.0:
            fuentes.append(f_marca)
        else:
            fuentes.append(fuente_que_cabe(d, texto, ancho_txt, max(12, int(f_marca.size * escala)), cfg, negrita))
    alturas = [int(f.size * 1.25) for f in fuentes]
    total = sum(alturas)
    y = y0 + (sh - total) / 2

    if hay_emb:
        e = emblema(tam_emb, cfg)
        bloque = tam_emb + int(sh * 0.15) + max(ancho_texto(d, t, f) for (t, _, _), f in zip(lineas, fuentes))
        xe = x0 + (sw - bloque) // 2
        img.alpha_composite(e, (xe, y0 + (sh - tam_emb) // 2))
        xt = xe + tam_emb + int(sh * 0.15)
        for (texto, _, _), f, a in zip(lineas, fuentes, alturas):
            texto_izq(img, texto, xt, y + a / 2, f, cfg["_ct"])
            y += a
    else:
        for (texto, _, _), f, a in zip(lineas, fuentes, alturas):
            texto_centrado(img, texto, w / 2, y + a / 2, f, cfg["_ct"])
            y += a
    return img


def hacer_plantilla(w, h, cfg, **_):
    """Post o miniatura con la identidad de la marca: emblema arriba, título y pie con el usuario."""
    img = fondo(w, h, cfg)
    d = ImageDraw.Draw(img)
    m = int(min(w, h) * 0.07)

    e = emblema(int(min(w, h) * 0.16), cfg)
    img.alpha_composite(e, (m, m))

    titulo = cfg.get("eslogan") or cfg["marca"]
    f_t = fuente_que_cabe(d, titulo, w - 2 * m, int(h * 0.12), cfg)
    texto_centrado(img, titulo, w / 2, h * 0.5, f_t, cfg["_ct"])

    # Barra inferior
    alto_barra = int(h * 0.11)
    barra = Image.new("RGBA", (w, alto_barra), (0, 0, 0, 70))
    img.alpha_composite(barra, (0, h - alto_barra))
    pie = cfg.get("usuario") or cfg["marca"]
    f_p = fuente_que_cabe(d, pie, w - 2 * m, int(alto_barra * 0.45), cfg)
    texto_izq(img, pie, m, h - alto_barra / 2, f_p, cfg["_ct"], sombra=False)
    return img


def hacer_vertical(w, h, cfg, **_):
    """Historias, portadas de TikTok y de Shorts. Deja libres arriba y abajo para la interfaz de la app."""
    img = fondo(w, h, cfg)
    d = ImageDraw.Draw(img)
    e = emblema(int(w * 0.36), cfg)
    img.alpha_composite(e, ((w - e.width) // 2, int(h * 0.27)))

    f_m = fuente_que_cabe(d, cfg["marca"], int(w * 0.84), int(w * 0.13), cfg)
    texto_centrado(img, cfg["marca"], w / 2, h * 0.56, f_m, cfg["_ct"])
    if cfg.get("eslogan"):
        f_e = fuente_que_cabe(d, cfg["eslogan"], int(w * 0.84), int(w * 0.055), cfg, negrita=False)
        texto_centrado(img, cfg["eslogan"], w / 2, h * 0.63, f_e, cfg["_ct"])
    if cfg.get("usuario"):
        f_u = fuente_que_cabe(d, cfg["usuario"], int(w * 0.7), int(w * 0.05), cfg)
        texto_centrado(img, cfg["usuario"], w / 2, h * 0.72, f_u, cfg["_ct"])
    return img


def hacer_destacada(w, h, cfg, **_):
    """Portada de destacada de Instagram: solo se ve el círculo central."""
    img = fondo(w, h, cfg)
    e = emblema(int(w * 0.42), cfg, fondo_circulo=cfg.get("_logo") is None)
    img.alpha_composite(e, ((w - e.width) // 2, (h - e.height) // 2))
    return img


def hacer_marca_agua_cuadrada(w, h, cfg, **_):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    e = emblema(int(w * 0.92), cfg)
    img.alpha_composite(e, ((w - e.width) // 2, (h - e.height) // 2))
    return img


def hacer_marca_agua_texto(w, h, cfg, color=(255, 255, 255), **_):
    """PNG transparente con emblema + usuario para poner encima de los vídeos."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tam_e = int(h * 0.8)
    e = emblema(tam_e, cfg)
    img.alpha_composite(e, (int(h * 0.1), (h - tam_e) // 2))
    texto = cfg.get("usuario") or cfg["marca"]
    x = int(h * 0.1) + tam_e + int(h * 0.15)
    f = fuente_que_cabe(d, texto, w - x - int(h * 0.1), int(h * 0.45), cfg)
    sombra = luminancia(color) > 128
    texto_izq(img, texto, x, h / 2, f, color + (235,), sombra=sombra)
    return img


GENERADORES = {
    "perfil": hacer_perfil,
    "banner": hacer_banner,
    "plantilla": hacer_plantilla,
    "vertical": hacer_vertical,
    "destacada": hacer_destacada,
    "marca_agua_cuadrada": hacer_marca_agua_cuadrada,
    "marca_agua_texto": hacer_marca_agua_texto,
}

DONDE_SUBIR = {
    "youtube": "YouTube Studio > Personalización > Imagen de marca (perfil, banner y marca de agua).",
    "tiktok": "Perfil > Editar perfil (foto). La portada se elige al publicar el vídeo; la marca de agua se añade en el editor de vídeo.",
    "instagram": "Perfil > Editar perfil (foto). Posts e historias al publicar; la portada de destacada en Editar destacada > Editar portada.",
    "x": "Perfil > Editar perfil (foto y encabezado).",
    "twitch": "Configuración > Perfil (foto y banner de perfil). La marca de agua se añade como fuente de imagen en OBS.",
}


# --------------------------------------------------------------------------- principal

def preparar(cfg):
    if not cfg.get("marca"):
        sys.exit("La configuración necesita al menos 'marca'.")
    col = cfg.get("colores", {})
    cfg["_c1"] = hex_rgb(col.get("primario", "#6C5CE7"))
    cfg["_c2"] = hex_rgb(col.get("secundario", "#00B894"))
    if col.get("texto"):
        cfg["_ct"] = hex_rgb(col["texto"])
    else:
        media = mezclar(cfg["_c1"], cfg["_c2"], 0.5)
        cfg["_ct"] = (255, 255, 255) if luminancia(media) < 160 else (20, 20, 30)
    cfg["_ini"] = cfg.get("iniciales") or iniciales(cfg["marca"])
    cfg["_logo"] = cargar_imagen(cfg.get("logo"))
    cfg["_foto"] = cargar_imagen(cfg.get("foto"))
    return cfg


def vista_previa(archivos, destino):
    """Hoja de contactos con todas las imágenes, para revisarlas de un vistazo."""
    celda, pad, alto_txt = 300, 20, 34
    cols = 5
    filas = math.ceil(len(archivos) / cols)
    hoja = Image.new("RGB", (cols * (celda + pad) + pad, filas * (celda + pad + alto_txt) + pad), (235, 235, 240))
    d = ImageDraw.Draw(hoja)
    f = fuente(15, False)
    for i, (etiqueta, ruta) in enumerate(archivos):
        im = Image.open(ruta).convert("RGBA")
        im.thumbnail((celda, celda), Image.LANCZOS)
        cx = pad + (i % cols) * (celda + pad)
        cy = pad + (i // cols) * (celda + pad + alto_txt)
        # Cuadros grises para que se vean las zonas transparentes
        tablero = Image.new("RGBA", im.size, (200, 200, 205, 255))
        dt = ImageDraw.Draw(tablero)
        for yy in range(0, im.height, 12):
            for xx in range(0, im.width, 12):
                if (xx // 12 + yy // 12) % 2:
                    dt.rectangle([xx, yy, xx + 11, yy + 11], fill=(170, 170, 178, 255))
        tablero.alpha_composite(im)
        hoja.paste(tablero.convert("RGB"), (cx + (celda - im.width) // 2, cy + (celda - im.height) // 2))
        d.text((cx + celda / 2, cy + celda + alto_txt / 2), etiqueta, font=f, fill=(40, 40, 50), anchor="mm")
    hoja.save(destino)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ruta_cfg = Path(sys.argv[1])
    cfg = json.loads(ruta_cfg.read_text(encoding="utf-8"))
    # Las rutas de logo/foto son relativas al archivo de configuración
    for k in ("logo", "foto", "fuente"):
        if cfg.get(k) and not Path(cfg[k]).expanduser().is_absolute():
            cfg[k] = str((ruta_cfg.parent / cfg[k]).resolve())
    cfg = preparar(cfg)

    redes = cfg.get("redes") or list(DONDE_SUBIR)
    desconocidas = [r for r in redes if r not in MEDIDAS]
    if desconocidas:
        sys.exit(f"Redes no soportadas: {desconocidas}. Disponibles: {[k for k in MEDIDAS if not k.startswith('_')]}")

    base = Path(cfg.get("salida", "kit-redes"))
    if not base.is_absolute():
        base = (ruta_cfg.parent / base).resolve()
    carpeta = base / slug(cfg["marca"])
    carpeta.mkdir(parents=True, exist_ok=True)

    generados = []
    leeme = [f"Kit de imágenes: {cfg['marca']}", ""]
    for red in redes:
        dir_red = carpeta / red
        dir_red.mkdir(exist_ok=True)
        leeme.append(f"== {red.upper()} ==")
        leeme.append(f"Dónde se sube: {DONDE_SUBIR.get(red, '')}")
        for nombre, spec in MEDIDAS[red].items():
            gen = GENERADORES[spec["tipo"]]
            w, h = spec["w"], spec["h"]
            variantes = [("", {})]
            if spec["tipo"] == "marca_agua_texto":
                variantes = [("_clara", {"color": (255, 255, 255)}), ("_oscura", {"color": (20, 20, 30)})]
            for sufijo, extra in variantes:
                img = gen(w, h, cfg, zona_segura=spec.get("zona_segura"), **extra)
                archivo = dir_red / f"{red}_{nombre}{sufijo}.png"
                if nombre.startswith("marca_de_agua"):
                    img.save(archivo, optimize=True)
                else:
                    img.convert("RGB").save(archivo, optimize=True)
                generados.append((f"{red}/{nombre}{sufijo}", archivo))
                leeme.append(f"  {archivo.name:42s} {w} x {h} px")
        leeme.append("")

    leeme.append("Las marcas de agua son PNG con fondo transparente.")
    leeme.append("Las plantillas (posts, miniatura) son una base: cambia el texto en Canva/Figma si lo necesitas.")
    (carpeta / "LEEME.txt").write_text("\n".join(leeme), encoding="utf-8")
    vista_previa(generados, carpeta / "vista_previa.png")

    zip_ruta = base / f"{slug(cfg['marca'])}-kit-redes.zip"
    with zipfile.ZipFile(zip_ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(carpeta.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(base))

    print(f"Listo: {len(generados)} imágenes")
    print(f"Carpeta: {carpeta}")
    print(f"Vista previa: {carpeta / 'vista_previa.png'}")
    print(f"ZIP: {zip_ruta}")


if __name__ == "__main__":
    main()
