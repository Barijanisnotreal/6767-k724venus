#!/usr/bin/env python3
# Uso: python construir.py
import json, sys
from datetime import date, timedelta
from pathlib import Path
from PIL import Image, ImageOps

BASE_URL = 'https://barijanisnotreal.github.io/6767-k724venus'
REPO = Path(__file__).parent
W, H = 1080, 540  # relación 2:1, ideal para un widget 4x2

def main():
    agenda = json.loads((REPO / 'agenda.json').read_text(encoding='utf-8'))
    inicio = date.fromisoformat(agenda['inicio'])
    (REPO / 'img').mkdir(exist_ok=True)
    (REPO / 'dias').mkdir(exist_ok=True)
    for i, e in enumerate(agenda['entradas']):
        dia = date.fromisoformat(e['fecha']) if 'fecha' in e else inicio + timedelta(days=i)
        origen = REPO / 'originales' / e['imagen']
        if not origen.exists():
            sys.exit(f'Falta la imagen: {origen}')
        nombre = f'img/{dia.isoformat()}-{origen.stem}.webp'
        if not (REPO / nombre).exists():  # solo procesa las fotos nuevas
            img = ImageOps.fit(Image.open(origen).convert('RGB'), (W, H))
            img.save(REPO / nombre, 'WEBP', quality=78)
        datos = {
            'publish_date': dia.isoformat(),
            'title': e['titulo'],
            'text': e['texto'],
            'image': f'{BASE_URL}/{nombre}',
        }
        (REPO / 'dias' / f'{dia:%Y%m%d}.json').write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Listo:', len(agenda['entradas']), 'días')

main()