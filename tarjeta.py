#!/usr/bin/env python3
"""Tarjeta cuadrada con mensaje editable, calendario automático y corazón.

Uso suelto (vista previa):
    python tarjeta.py --fecha 22/01/2027 --texto "Hola\\nmundo" --firma "Con cariño" --color red

construir.py la usa para generar las imágenes de la agenda.
"""
import argparse
import math
import sys
from datetime import date, datetime
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

# ---------------------------------------------------------------- ajustes
FECHA = date.today().strftime("%d/%m/%Y")
TEXTO = "Escribe aquí tu mensaje"
FIRMA = ""
COLOR = "red"                 # color principal: nombre ("red", "purple"...) o "#RRGGBB"
ARCHIVO_SALIDA = "tarjeta.png"
TAMANO = 540                  # lado final en px (las imágenes del repo son 540 × 540)
FONDO_TRANSPARENTE = True     # esquinas redondeadas transparentes
COLOR_TEXTO = "#2B2B2B"
BASE = 1080                   # el diseño se define a 1080 px y se escala

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

FUENTES = {
    "serif": ["georgia.ttf", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"],
    "serif_negrita": ["georgiab.ttf", "DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"],
    "serif_cursiva": ["georgiai.ttf", "DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf"],
    "sans_negrita": ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"],
}


# ---------------------------------------------------------------- utilidades
def cargar_fuente(tipo: str, tamano: int) -> ImageFont.FreeTypeFont:
    for nombre in FUENTES[tipo]:
        try:
            return ImageFont.truetype(nombre, tamano)
        except OSError:
            continue
    return ImageFont.load_default(tamano)


def leer_fecha(texto: str) -> date:
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto.strip(), formato).date()
        except ValueError:
            pass
    raise ValueError(f"Fecha no válida: {texto!r} (usa DD/MM/AAAA)")


def leer_color(texto: str) -> tuple:
    try:
        return ImageColor.getrgb(texto.strip())[:3]
    except ValueError:
        raise ValueError(f"Color no válido: {texto!r} (usa un nombre como 'red' o '#RRGGBB')")


def mezclar(c1: tuple, c2: tuple, t: float) -> tuple:
    """t=0 → c1, t=1 → c2."""
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


def es_claro(c: tuple) -> bool:
    def canal(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.45


def dibujar_texto_centrado(draw, texto, cx, y, fuente, color):
    caja = draw.textbbox((0, 0), texto, font=fuente)
    draw.text((cx - (caja[2] - caja[0]) / 2 - caja[0], y - caja[1]), texto,
              font=fuente, fill=color)


def fuente_que_quepa(draw, texto, tipo, tamano, ancho_max, minimo):
    while True:
        fuente = cargar_fuente(tipo, tamano)
        caja = draw.textbbox((0, 0), texto, font=fuente)
        if caja[2] - caja[0] <= ancho_max or tamano <= minimo:
            return fuente
        tamano -= 2


def partir_lineas(draw, texto, fuente, ancho_max):
    lineas = []
    for parrafo in texto.split("\n"):
        actual = ""
        for palabra in parrafo.split():
            prueba = f"{actual} {palabra}".strip()
            if not actual or draw.textlength(prueba, font=fuente) <= ancho_max:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
    return lineas


def puntos_corazon(cx, cy, ancho):
    k = ancho / 32
    puntos = []
    for i in range(720):
        t = 2 * math.pi * i / 720
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        puntos.append((cx + x * k, cy - (y + 2.5) * k))
    return puntos


# ---------------------------------------------------------------- dibujo
def crear_tarjeta(fecha: date, mensaje: str, firma: str = "", color: str = COLOR,
                  tamano: int = TAMANO, transparente: bool = FONDO_TRANSPARENTE) -> Image.Image:
    """Devuelve la tarjeta como imagen RGBA de tamano × tamano px."""
    principal = leer_color(color)
    blanco = (255, 255, 255)
    fondo = mezclar(principal, blanco, 0.94)
    tinte = mezclar(principal, blanco, 0.80)
    sobre_color = COLOR_TEXTO if es_claro(principal) else "#FFFFFF"
    acento = mezclar(principal, (0, 0, 0), 0.35) if es_claro(principal) else principal

    # Se dibuja al doble (mín. 1080 px) y se reduce: bordes y letras más finos.
    s = max(BASE, tamano * 2)

    def px(v):
        return round(v * s / BASE)

    imagen = Image.new("RGBA", (s, s), (0, 0, 0, 0) if transparente else fondo + (255,))
    draw = ImageDraw.Draw(imagen)
    draw.rounded_rectangle((0, 0, s - 1, s - 1), radius=px(110), fill=fondo)
    draw.rounded_rectangle((px(28), px(28), s - px(28), s - px(28)), radius=px(85),
                           outline=tinte, width=px(4))

    # Bloque de calendario
    bx, by, bw, bh = px(110), px(110), px(300), px(340)
    y_corte = by + px(250)
    draw.rounded_rectangle((bx + px(10), by + px(12), bx + bw + px(10), by + bh + px(12)),
                           radius=px(36), fill=tinte)
    draw.rounded_rectangle((bx, by, bx + bw, by + bh), radius=px(36), fill=blanco)
    draw.rounded_rectangle((bx, by, bx + bw, y_corte), radius=px(36), fill=principal)
    draw.rectangle((bx, y_corte - px(40), bx + bw, y_corte), fill=principal)

    dia_semana = DIAS[fecha.weekday()].upper()
    fuente_dia = fuente_que_quepa(draw, dia_semana, "sans_negrita", px(38), bw - px(40), px(20))
    caja_dia = draw.textbbox((0, 0), dia_semana, font=fuente_dia)
    y_dia = by + px(14) + max(0, (px(62) - (caja_dia[3] - caja_dia[1])) // 2)
    dibujar_texto_centrado(draw, dia_semana, bx + bw // 2, y_dia, fuente_dia, sobre_color)

    fuente_numero = cargar_fuente("serif_negrita", px(150))
    caja_num = draw.textbbox((0, 0), str(fecha.day), font=fuente_numero)
    altura_num = caja_num[3] - caja_num[1]
    y_num = by + px(62) + max(0, (px(170) - altura_num) // 2)
    dibujar_texto_centrado(draw, str(fecha.day), bx + bw // 2, y_num,
                           fuente_numero, sobre_color)

    mes = MESES[fecha.month - 1].capitalize()
    fuente_mes = fuente_que_quepa(draw, mes, "serif", px(50), bw - px(40), px(24))
    caja_mes = draw.textbbox((0, 0), mes, font=fuente_mes)
    altura_mes = caja_mes[3] - caja_mes[1]
    y_mes = y_corte + max(0, ((by + bh - y_corte) - altura_mes) // 2)
    dibujar_texto_centrado(draw, mes, bx + bw // 2, y_mes, fuente_mes, COLOR_TEXTO)

    # Corazón (sustituye a la flor)
    hx, hy = (bx + bw + s - px(110)) // 2, by + bh // 2
    draw.ellipse((hx - px(185), hy - px(185), hx + px(185), hy + px(185)),
                 fill=mezclar(principal, blanco, 0.86))
    draw.polygon(puntos_corazon(hx, hy, px(290)), fill=principal)
    brillo = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(brillo).ellipse((hx - px(95), hy - px(95), hx - px(45), hy - px(55)),
                                   fill=(255, 255, 255, 110))
    imagen.alpha_composite(brillo)
    draw = ImageDraw.Draw(imagen)

    # Mensaje (se reduce solo hasta que cabe)
    x0, x1 = px(110), s - px(110)
    y0, y1 = px(500), (px(850) if firma.strip() else px(960))
    tam = px(68)
    while True:
        fuente_msg = cargar_fuente("serif", tam)
        lineas = partir_lineas(draw, mensaje.strip(), fuente_msg, x1 - x0)
        alto_linea = round(tam * 1.3)
        anchos_ok = all(draw.textlength(l, font=fuente_msg) <= x1 - x0 for l in lineas)
        if (len(lineas) * alto_linea <= y1 - y0 and anchos_ok) or tam <= px(26):
            break
        tam -= 2
    caja_ref = draw.textbbox((0, 0), "Ág", font=fuente_msg)
    y = y0 + ((y1 - y0) - len(lineas) * alto_linea) // 2
    for linea in lineas:
        if linea:
            dibujar_texto_centrado(draw, linea, s // 2, y + (alto_linea - (caja_ref[3] - caja_ref[1])) // 2
                                   + (draw.textbbox((0, 0), linea, font=fuente_msg)[1] - caja_ref[1]),
                                   fuente_msg, COLOR_TEXTO)
        y += alto_linea

    # Subtítulo / firma
    if firma.strip():
        lineas_firma = [l for l in firma.strip().split("\n") if l.strip()][:2]
        alto = px(56)
        y = px(925) - (len(lineas_firma) * alto) // 2
        for linea in lineas_firma:
            fuente_firma = fuente_que_quepa(draw, linea, "serif_cursiva", px(46), x1 - x0, px(24))
            caja = draw.textbbox((0, 0), linea, font=fuente_firma)
            dibujar_texto_centrado(draw, linea, s // 2, y + (alto - (caja[3] - caja[1])) // 2,
                                   fuente_firma, acento)
            y += alto

    if s != tamano:
        imagen = imagen.resize((tamano, tamano), Image.LANCZOS)
    return imagen


def guardar(imagen: Image.Image, salida) -> Path:
    destino = Path(salida).expanduser().resolve()
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.suffix.lower() == ".webp":
        imagen.save(destino, "WEBP", quality=90, method=6)
    else:
        imagen.save(destino, "PNG", optimize=True)
    return destino


def dibujar_tarjeta(fecha_texto, mensaje, firma, salida, tamano=TAMANO,
                    transparente=FONDO_TRANSPARENTE, color=COLOR):
    fecha = leer_fecha(fecha_texto)
    destino = guardar(crear_tarjeta(fecha, mensaje, firma, color, tamano, transparente), salida)
    print(f"Imagen creada: {destino}")
    print(f"Fecha: {fecha.strftime('%d/%m/%Y')} — {DIAS[fecha.weekday()].capitalize()}")
    print(f"Tamaño: {tamano} × {tamano} px")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Crea una tarjeta cuadrada con mensaje editable y calendario automático."
    )
    parser.add_argument("--fecha", default=FECHA, help="Fecha DD/MM/AAAA")
    parser.add_argument("--texto", default=TEXTO, help="Mensaje de la tarjeta")
    parser.add_argument("--firma", "--subtitulo", default=FIRMA, help="Firma o subtítulo")
    parser.add_argument("--color", default=COLOR, help="Color principal (por defecto red)")
    parser.add_argument("--salida", default=ARCHIVO_SALIDA, help="Archivo resultante (.png o .webp)")
    parser.add_argument("--tamano", type=int, default=TAMANO, help="Lado de la imagen en píxeles")
    parser.add_argument("--fondo-opaco", action="store_true", help="Rellena también las esquinas")
    args = parser.parse_args()

    if args.tamano < 200:
        parser.error("Usa un tamaño de al menos 200 px.")

    # Permite escribir saltos de línea como \n en la línea de comandos.
    texto = args.texto.replace(r"\n", "\n")
    firma = args.firma.replace(r"\n", "\n")

    dibujar_tarjeta(
        fecha_texto=args.fecha,
        mensaje=texto,
        firma=firma,
        salida=args.salida,
        tamano=args.tamano,
        transparente=FONDO_TRANSPARENTE and not args.fondo_opaco,
        color=args.color,
    )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
