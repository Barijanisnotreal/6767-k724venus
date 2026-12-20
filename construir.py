#!/usr/bin/env python3
"""Genera img/*.webp y dias/AAAAMMDD.json a partir de agenda.json.

Uso:
    python construir.py                      # todos los días que tengan contenido
    python construir.py --semana 2027-01-22  # solo esa fecha y los 6 días siguientes
    python construir.py --desde 2027-01-22 --hasta 2027-02-04
"""
import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageOps

from tarjeta import COLOR, crear_tarjeta, guardar

BASE_URL = 'https://barijanisnotreal.github.io/6767-k724venus'
REPO = Path(__file__).parent
W, H = 540, 540  # relación 1:1, ideal para un widget 2x2


def leer_entradas(agenda):
    """Devuelve {fecha: entrada}; si una fecha se repite, gana la última."""
    inicio = date.fromisoformat(agenda['inicio'])
    entradas = {}
    for i, e in enumerate(agenda['entradas']):
        dia = date.fromisoformat(e['fecha']) if e.get('fecha') else inicio + timedelta(days=i)
        entradas[dia] = e
    return entradas


def construir_dia(dia, e, agenda):
    """Crea la imagen y el JSON de un día. Devuelve 'foto', 'tarjeta' o None (vacío)."""
    tarjeta = e.get('tarjeta') or {}
    mensaje = (tarjeta.get('mensaje') or e.get('texto') or '').strip()
    subtitulo = (tarjeta.get('subtitulo') or '').strip()

    if e.get('imagen', '').strip():
        origen = REPO / 'originales' / e['imagen'].strip()
        if not origen.exists():
            sys.exit(f'Falta la imagen: {origen}')
        nombre = f'img/{dia.isoformat()}-{origen.stem}.webp'
        if not (REPO / nombre).exists():  # solo procesa las fotos nuevas
            img = ImageOps.fit(ImageOps.exif_transpose(Image.open(origen)).convert('RGB'), (W, H))
            img.save(REPO / nombre, 'WEBP', quality=78)
        tipo = 'foto'
    elif mensaje or subtitulo:
        nombre = f'img/{dia.isoformat()}-tarjeta.webp'
        color = (tarjeta.get('color') or agenda.get('color_tarjeta') or COLOR).strip()
        imagen = crear_tarjeta(dia, mensaje, subtitulo, color, W,
                               transparente=agenda.get('esquinas_transparentes', False))
        guardar(imagen, REPO / nombre)
        tipo = 'tarjeta'
    else:
        return None

    # Borra imágenes antiguas de ese mismo día (p. ej. si cambiaste de foto a tarjeta)
    for vieja in (REPO / 'img').glob(f'{dia.isoformat()}-*.webp'):
        if vieja.name != Path(nombre).name:
            vieja.unlink()

    datos = {
        'publish_date': dia.isoformat(),
        'title': e.get('titulo', ''),
        'text': e.get('texto', ''),
        'image': f'{BASE_URL}/{nombre}',
    }
    (REPO / 'dias' / f'{dia:%Y%m%d}.json').write_text(
        json.dumps(datos, ensure_ascii=False, indent=2), encoding='utf-8')
    return tipo


def main():
    p = argparse.ArgumentParser(description='Construye los días de la agenda.')
    p.add_argument('--semana', type=date.fromisoformat, help='AAAA-MM-DD: ese día y los 6 siguientes')
    p.add_argument('--desde', type=date.fromisoformat, help='AAAA-MM-DD (incluido)')
    p.add_argument('--hasta', type=date.fromisoformat, help='AAAA-MM-DD (incluido)')
    args = p.parse_args()
    if args.semana:
        args.desde, args.hasta = args.semana, args.semana + timedelta(days=6)

    agenda = json.loads((REPO / 'agenda.json').read_text(encoding='utf-8'))
    (REPO / 'img').mkdir(exist_ok=True)
    (REPO / 'dias').mkdir(exist_ok=True)

    hechos, vacios = [], []
    for dia, e in sorted(leer_entradas(agenda).items()):
        if (args.desde and dia < args.desde) or (args.hasta and dia > args.hasta):
            continue
        tipo = construir_dia(dia, e, agenda)
        (hechos if tipo else vacios).append(dia)
        if tipo:
            print(f'  {dia}  {tipo}')

    print(f'Listo: {len(hechos)} días construidos.')
    if vacios and (args.desde or args.hasta):
        print('Sin rellenar (no se publican):', ', '.join(d.strftime('%d/%m') for d in vacios))


if __name__ == '__main__':
    main()
