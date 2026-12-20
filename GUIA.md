# Guía rápida

Cada día del widget es un archivo `dias/AAAAMMDD.json` con su imagen `img/….webp` (540 × 540).
Tú solo editas **`agenda.json`** y ejecutas **`construir.py`**; el resto se genera solo.

## 1. Rellena un día en `agenda.json`

Busca la fecha (cada día lleva una etiqueta `_dia`, p. ej. `"viernes 22 de enero de 2027"`) y elige **una** de estas dos opciones:

**A) Foto propia:** copia la foto a `originales/` y pon su nombre en `imagen`.

```json
"imagen": "playa.jpg",
```

**B) Tarjeta generada** (calendario + corazón + mensaje): deja `imagen` vacío y rellena `tarjeta`.

```json
"imagen": "",
"tarjeta": {
  "mensaje": "Primera línea\nSegunda línea",
  "subtitulo": "Firma, autor o lo que quieras",
  "color": "red"
}
```

- `color`: un nombre en inglés (`red`, `purple`, `teal`, `gold`…) o un código `#RRGGBB`. Si lo dejas vacío, se usa `color_tarjeta` (arriba del archivo; por defecto `red`).
- `\n` = salto de línea. El texto se reduce solo para que quepa.
- `subtitulo` es opcional.

`titulo` y `texto` son opcionales: se copian al JSON del día por si el widget los muestra. Si un día está completamente vacío, **no se publica**.

## 2. Construye la semana

```powershell
python construir.py --semana 2027-01-22
```

Esto genera ese día y los 6 siguientes, y avisa de los días que siguen vacíos. Otras opciones:

```powershell
python construir.py                                      # todos los días con contenido
python construir.py --desde 2027-02-01 --hasta 2027-02-14
```

## 3. Súbelo a GitHub

```powershell
git add -A
git commit -m "Semana del 22/01"
git push
```

## Probar una tarjeta sin tocar la agenda

```powershell
python tarjeta.py --fecha 14/02/2027 --texto "Te quiero\nun montón" --firma "San Valentín" --color crimson --salida prueba.png
```

Añade `--fondo-opaco` para rellenar también las esquinas. En la agenda las esquinas salen opacas; para hacerlas transparentes pon `"esquinas_transparentes": true` en `agenda.json`.

Requisitos: Python 3 y Pillow (`pip install pillow`).
