"""Vista de prueba de las piezas Staunton de KHESS.

Genera dos imágenes:
- vista_piezas.png: las 12 piezas a tamaño real (85 px) sobre fondos
  claros y oscuros, más una fila de promoción a 46 px.
- vista_piezas_zoom.png: las 12 piezas ampliadas para revisar siluetas.
"""

import os
import sys

import pygame

import piezas_arte
import tema


ANCHO = 900
ALTO = 780

COLUMNAS = [
    ("K", "Rey"),
    ("Q", "Reina"),
    ("R", "Torre"),
    ("B", "Alfil"),
    ("N", "Caballo"),
    ("P", "Peón"),
]

FILAS = [
    ("w", tema.TABLERO_CLARO, "Blancas · fondo claro"),
    ("w", tema.TABLERO_OSCURO, "Blancas · fondo oscuro"),
    ("b", tema.TABLERO_CLARO, "Negras · fondo claro"),
    ("b", tema.TABLERO_OSCURO, "Negras · fondo oscuro"),
]


def _texto(pantalla, cadena, fuente, color, pos, alinear="topleft"):
    imagen = fuente.render(cadena, True, color)
    rect = imagen.get_rect(**{alinear: pos})
    pantalla.blit(imagen, rect)


def dibujar_vista(pantalla):
    pantalla.fill(tema.FONDO)

    fuente_titulo = tema.fuente("marca", 26)
    fuente_sub = tema.fuente("ui", 11)
    fuente_etiqueta = tema.fuente("ui", 9)
    fuente_nombre = tema.fuente("ui", 10)

    _texto(
        pantalla,
        "Piezas Staunton",
        fuente_titulo,
        tema.TEXTO,
        (32, 24),
    )
    _texto(
        pantalla,
        "Doce piezas sobre fondo claro y oscuro · tamaño real 85 px",
        fuente_sub,
        tema.TEXTO_SUAVE,
        (34, 58),
    )

    x0 = 130
    y0 = 104
    celda = 120
    lado_tile = 112

    for indice, (_, nombre) in enumerate(COLUMNAS):
        _texto(
            pantalla,
            nombre,
            fuente_nombre,
            tema.TEXTO_SUAVE,
            (x0 + indice * celda + lado_tile // 2, y0 - 18),
            alinear="midtop",
        )

    for fila, (color, color_fondo, etiqueta) in enumerate(FILAS):
        _texto(
            pantalla,
            etiqueta,
            fuente_etiqueta,
            tema.TEXTO_SUAVE,
            (12, y0 + fila * celda + lado_tile // 2),
            alinear="midleft",
        )

        for columna, (tipo, _) in enumerate(COLUMNAS):
            x = x0 + columna * celda
            y = y0 + fila * celda

            tile = pygame.Rect(x + 4, y + 4, lado_tile, lado_tile)
            pygame.draw.rect(pantalla, color_fondo, tile, border_radius=10)
            pygame.draw.rect(
                pantalla,
                tema.BORDE,
                tile,
                1,
                border_radius=10,
            )

            pieza = piezas_arte.superficie_pieza(color + tipo, 85)
            pantalla.blit(pieza, pieza.get_rect(center=tile.center))

    # Fila de promoción a tamaño reducido.
    _texto(
        pantalla,
        "Promoción · 46 px",
        fuente_sub,
        tema.TEXTO_SUAVE,
        (32, 626),
    )

    mini_tipos = [
        ("w", "Q"), ("w", "R"), ("w", "B"), ("w", "N"),
        ("b", "Q"), ("b", "R"), ("b", "B"), ("b", "N"),
    ]

    inicio_x = 170
    for indice, (color, tipo) in enumerate(mini_tipos):
        x = inicio_x + indice * 70
        tile = pygame.Rect(x, 646, 58, 58)
        pygame.draw.rect(
            pantalla,
            tema.TABLERO_CLARO,
            tile,
            border_radius=8,
        )
        pygame.draw.rect(
            pantalla,
            tema.BORDE,
            tile,
            1,
            border_radius=8,
        )

        pieza = piezas_arte.superficie_pieza(color + tipo, 46)
        pantalla.blit(pieza, pieza.get_rect(center=tile.center))

    _texto(
        pantalla,
        "Generado por vista_piezas.py · sin glifos ni fuentes de piezas",
        fuente_etiqueta,
        tema.TEXTO_TENUE,
        (32, 742),
    )


def dibujar_zoom(pantalla):
    pantalla.fill(tema.FONDO)

    fuente_titulo = tema.fuente("marca", 22)
    fuente_nombre = tema.fuente("ui", 9)

    _texto(
        pantalla,
        "Detalle de siluetas · 140 px",
        fuente_titulo,
        tema.TEXTO,
        (28, 20),
    )

    x0 = 28
    y0 = 70
    celda = 150

    for fila, color in enumerate(("w", "b")):
        for columna, (tipo, nombre) in enumerate(COLUMNAS):
            x = x0 + columna * celda
            y = y0 + fila * celda

            fondo = (
                tema.TABLERO_CLARO
                if color == "w"
                else tema.TABLERO_OSCURO
            )

            tile = pygame.Rect(x, y, 140, 140)
            pygame.draw.rect(pantalla, fondo, tile, border_radius=12)
            pygame.draw.rect(pantalla, tema.BORDE, tile, 1, border_radius=12)

            pieza = piezas_arte.superficie_pieza(color + tipo, 140)
            pantalla.blit(pieza, pieza.get_rect(center=tile.center))

            _texto(
                pantalla,
                ("Blancas " if color == "w" else "Negras ") + nombre,
                fuente_nombre,
                tema.TEXTO_SUAVE,
                (tile.centerx, tile.bottom + 4),
                alinear="midtop",
            )


def main():
    pygame.init()

    salida = sys.argv[1] if len(sys.argv) > 1 else "vista_piezas.png"
    salida_zoom = sys.argv[2] if len(sys.argv) > 2 else "vista_piezas_zoom.png"

    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("KHESS | Vista de piezas")
    dibujar_vista(pantalla)
    pygame.image.save(pantalla, salida)

    zoom = pygame.display.set_mode((940, 420))
    pygame.display.set_caption("KHESS | Detalle de piezas")
    dibujar_zoom(zoom)
    pygame.image.save(zoom, salida_zoom)

    print("Vista guardada:", os.path.abspath(salida))
    print("Zoom guardado:", os.path.abspath(salida_zoom))

    pygame.quit()


if __name__ == "__main__":
    main()
