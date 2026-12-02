"""Piezas de ajedrez Staunton vectoriales para KHESS.

La silueta del caballo está adaptada del conjunto clásico "Chess pieces"
de Cburnett (Wikimedia Commons), disponible bajo licencia BSD 3-Clause.
El resto de las piezas son trazados propios de KHESS.

https://commons.wikimedia.org/wiki/Category:SVG_chess_pieces

Cada pieza se dibuja con formas de Pygame (polígonos, elipses y líneas)
a una resolución 4x y después se reduce con ``smoothscale``. No se usan
glifos, fuentes de piezas ni imágenes externas.

La función pública es ``superficie_pieza(codigo, tamano)``: recibe un
código como ``"wK"`` o ``"bQ"`` y devuelve una Surface transparente.
"""

from functools import lru_cache
import math
import re

import pygame


_TOKEN = re.compile(
    r"[MLCZmlcz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?"
)


def _parse_svg_path(descripcion, muestras=16):
    """Parser mínimo para los paths absolutos del caballo clásico."""

    tokens = _TOKEN.findall(descripcion)
    indice = 0
    comando = None

    subcaminos = []
    puntos = []
    actual = (0.0, 0.0)
    inicio = (0.0, 0.0)

    def numero():
        nonlocal indice
        valor = float(tokens[indice])
        indice += 1
        return valor

    def cubica(p1, p2, p3):
        nonlocal actual
        x0, y0 = actual
        for paso in range(1, muestras + 1):
            t = paso / muestras
            mt = 1 - t
            x = (
                mt ** 3 * x0
                + 3 * mt * mt * t * p1[0]
                + 3 * mt * t * t * p2[0]
                + t ** 3 * p3[0]
            )
            y = (
                mt ** 3 * y0
                + 3 * mt * mt * t * p1[1]
                + 3 * mt * t * t * p2[1]
                + t ** 3 * p3[1]
            )
            puntos.append((x, y))
        actual = p3

    while indice < len(tokens):
        token = tokens[indice]

        if token and token[0].isalpha():
            comando = token
            indice += 1
            if comando in ("Z", "z"):
                if len(puntos) > 1:
                    puntos.append(inicio)
                    subcaminos.append(puntos)
                    puntos = []
                actual = inicio
                continue

        relativo = comando.islower()
        letra = comando.upper()

        if letra == "M":
            punto = (numero(), numero())
            if relativo:
                punto = (punto[0] + actual[0], punto[1] + actual[1])
            if len(puntos) > 1:
                subcaminos.append(puntos)
            puntos = [punto]
            inicio = punto
            actual = punto
            comando = "l" if relativo else "L"

        elif letra == "L":
            punto = (numero(), numero())
            if relativo:
                punto = (punto[0] + actual[0], punto[1] + actual[1])
            puntos.append(punto)
            actual = punto

        elif letra == "C":
            p1 = (numero(), numero())
            p2 = (numero(), numero())
            p3 = (numero(), numero())
            if relativo:
                p1 = (p1[0] + actual[0], p1[1] + actual[1])
                p2 = (p2[0] + actual[0], p2[1] + actual[1])
                p3 = (p3[0] + actual[0], p3[1] + actual[1])
            cubica(p1, p2, p3)

        else:
            indice += 1

    if len(puntos) > 1:
        subcaminos.append(puntos)

    return subcaminos


SUPERMUESTREO = 4

_CODIGOS_VALIDOS = {
    "wK", "wQ", "wR", "wB", "wN", "wP",
    "bK", "bQ", "bR", "bB", "bN", "bP",
}

# Materiales: luz superior, tono base, sombra y profundidad.
_MATERIALES = {
    "w": {
        "luz": (253, 245, 230),
        "base": (238, 221, 196),
        "sombra": (204, 177, 143),
        "profundo": (160, 129, 96),
        "brillo": (255, 252, 244),
        "oscuro": (96, 70, 48),
        "rim": (255, 250, 238),
    },
    "b": {
        "luz": (122, 94, 71),
        "base": (74, 54, 41),
        "sombra": (46, 33, 25),
        "profundo": (27, 18, 13),
        "brillo": (176, 141, 107),
        "oscuro": (12, 7, 4),
        "rim": (181, 146, 112),
    },
}

# Rango vertical útil de cada pieza dentro del lienzo 0..1.
_RANGOS = {
    "K": (0.10, 0.94),
    "Q": (0.17, 0.94),
    "R": (0.22, 0.94),
    "B": (0.16, 0.94),
    "N": (0.18, 0.955),
    "P": (0.33, 0.94),
}


# ---------------------------------------------------------------------------
# Utilidades de dibujo
# ---------------------------------------------------------------------------


def _px(valor, S):
    return int(round(valor * S))


def _punto(punto, S):
    return (_px(punto[0], S), _px(punto[1], S))


def _puntos(puntos, S):
    return [_punto(punto, S) for punto in puntos]


def _rect(cx, cy, rx, ry, S):
    return pygame.Rect(
        _px(cx - rx, S),
        _px(cy - ry, S),
        max(1, _px(2 * rx, S)),
        max(1, _px(2 * ry, S)),
    )


def _elipse(superficie, color, cx, cy, rx, ry, S):
    pygame.draw.ellipse(superficie, color, _rect(cx, cy, rx, ry, S))


def _poligono(superficie, color, puntos, S):
    pygame.draw.polygon(superficie, color, _puntos(puntos, S))


def _linea(superficie, color, inicio, fin, grosor, S):
    pygame.draw.line(
        superficie,
        color,
        _punto(inicio, S),
        _punto(fin, S),
        max(1, _px(grosor, S)),
    )


def _mezclar(color_a, color_b, t):
    t = max(0.0, min(1.0, t))
    return tuple(
        int(round(a + (b - a) * t))
        for a, b in zip(color_a, color_b)
    )


def _color_gradiente(material, t):
    if t < 0.30:
        return _mezclar(material["luz"], material["base"], t / 0.30)
    if t < 0.70:
        return _mezclar(
            material["base"],
            material["sombra"],
            (t - 0.30) / 0.40,
        )
    return _mezclar(
        material["sombra"],
        material["profundo"],
        (t - 0.70) / 0.30,
    )


def _perfil_lados(perfil, pasos=8):
    """Convierte un perfil (y, semiancho) en un polígono cerrado."""

    puntos = []

    for (y0, w0), (y1, w1) in zip(perfil, perfil[1:]):
        for indice in range(pasos):
            t = indice / pasos
            suave = t * t * (3 - 2 * t)
            ancho = w0 + (w1 - w0) * suave
            puntos.append((0.5 - ancho, y0 + (y1 - y0) * t))

    y_final, w_final = perfil[-1]
    puntos.append((0.5 - w_final, y_final))
    puntos.extend((1 - x, y) for x, y in reversed(puntos))

    return puntos


def _recortar(capa, mascara):
    """Recorta una capa a la silueta de la pieza."""
    capa.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return capa


# ---------------------------------------------------------------------------
# Siluetas
# ---------------------------------------------------------------------------


def _silueta_base(mascara, color, S):
    """Base escalonada con pie, plinto y toro superior."""

    perfil = [
        (0.842, 0.130),
        (0.850, 0.170),
        (0.858, 0.200),
        (0.866, 0.220),
        (0.874, 0.230),
        (0.882, 0.220),
        (0.890, 0.245),
        (0.900, 0.270),
        (0.912, 0.288),
        (0.926, 0.298),
        (0.940, 0.300),
        (0.950, 0.292),
        (0.958, 0.275),
    ]

    _poligono(mascara, color, _perfil_lados(perfil, 7), S)
    _elipse(mascara, color, 0.5, 0.842, 0.130, 0.020, S)
    _elipse(mascara, color, 0.5, 0.873, 0.230, 0.018, S)
    _elipse(mascara, color, 0.5, 0.956, 0.275, 0.012, S)


def _silueta_peon(mascara, color, S):
    perfil = [
        (0.842, 0.080),
        (0.820, 0.100),
        (0.785, 0.100),
        (0.735, 0.075),
        (0.690, 0.062),
        (0.650, 0.080),
        (0.620, 0.120),
    ]

    _poligono(mascara, color, _perfil_lados(perfil, 8), S)
    _elipse(mascara, color, 0.5, 0.615, 0.145, 0.026, S)
    _elipse(mascara, color, 0.5, 0.585, 0.095, 0.020, S)
    _elipse(mascara, color, 0.5, 0.465, 0.135, 0.135, S)


def _silueta_torre(mascara, color, S):
    perfil = [
        (0.842, 0.105),
        (0.805, 0.135),
        (0.750, 0.145),
        (0.660, 0.140),
        (0.560, 0.135),
        (0.470, 0.135),
        (0.415, 0.150),
        (0.395, 0.175),
    ]

    _poligono(mascara, color, _perfil_lados(perfil, 8), S)

    # Banda superior y almenas.
    _poligono(
        mascara,
        color,
        [
            (0.270, 0.390),
            (0.270, 0.310),
            (0.730, 0.310),
            (0.730, 0.390),
        ],
        S,
    )

    _poligono(
        mascara,
        color,
        [
            (0.270, 0.390),
            (0.270, 0.220),
            (0.360, 0.220),
            (0.360, 0.305),
            (0.393, 0.305),
            (0.393, 0.220),
            (0.483, 0.220),
            (0.483, 0.305),
            (0.516, 0.305),
            (0.516, 0.220),
            (0.606, 0.220),
            (0.606, 0.305),
            (0.639, 0.305),
            (0.639, 0.220),
            (0.730, 0.220),
            (0.730, 0.390),
        ],
        S,
    )

    _elipse(mascara, color, 0.5, 0.390, 0.230, 0.022, S)
    _elipse(mascara, color, 0.5, 0.405, 0.195, 0.028, S)

def _silueta_alfil(mascara, color, S):
    perfil = [
        (0.842, 0.080),
        (0.810, 0.098),
        (0.760, 0.090),
        (0.700, 0.065),
        (0.640, 0.060),
        (0.580, 0.085),
        (0.520, 0.110),
        (0.470, 0.130),
    ]

    _poligono(mascara, color, _perfil_lados(perfil, 8), S)
    _elipse(mascara, color, 0.5, 0.460, 0.120, 0.024, S)

    # Bulbo inferior de la mitra.
    _elipse(mascara, color, 0.5, 0.385, 0.150, 0.070, S)

    # Mitra puntiaguda con corte diagonal.
    _poligono(
        mascara,
        color,
        [
            (0.340, 0.410),
            (0.360, 0.330),
            (0.400, 0.260),
            (0.450, 0.205),
            (0.500, 0.175),
            (0.550, 0.205),
            (0.600, 0.260),
            (0.640, 0.330),
            (0.660, 0.410),
        ],
        S,
    )

    _elipse(mascara, color, 0.5, 0.385, 0.150, 0.055, S)
    _elipse(mascara, color, 0.500, 0.163, 0.021, 0.021, S)

    # Ojo de cerradura característico de la mitra.
    _elipse(mascara, (0, 0, 0, 0), 0.500, 0.290, 0.026, 0.058, S)
    pygame.draw.circle(
        mascara,
        (0, 0, 0, 0),
        (int(0.500 * S), int(0.228 * S)),
        max(1, int(0.018 * S)),
    )


_CABALLO_CLASICO = (
    "M 22,10 C 32.5,11 38.5,18 38,39 L 15,39 C 15,30 25,32.5 23,18",
    "M 24,18 C 24.38,20.91 18.45,25.37 16,27 C 13,29 13.18,31.34 11,31 "
    "C 9.958,30.06 12.41,27.96 11,28 C 10,28 11.19,29.23 10,30 "
    "C 9,30 5.997,31 6,26 C 6,24 12,14 12,14 C 12,14 13.89,12.1 14,10.5 "
    "C 13.27,9.506 13.5,8.5 13.5,7.5 C 14.5,6.5 16.5,10 16.5,10 "
    "L 18.5,10 C 18.5,10 19.28,8.008 21,7 C 22,7 22,10 22,10",
)


def _silueta_caballo(mascara, color, S):
    """Cabeza de caballo clásica, adaptada del set Cburnett."""

    for descripcion in _CABALLO_CLASICO:
        for subcamino in _parse_svg_path(descripcion):
            puntos = []
            for x, y in subcamino:
                nx = 0.20 + (x - 6.0) / 32.0 * 0.60
                ny = 0.18 + (y - 7.0) / 32.0 * 0.775
                puntos.append((int(nx * S), int(ny * S)))
            if len(puntos) >= 3:
                pygame.draw.polygon(mascara, color, puntos)

    # Pie ancho y acampanado, a juego con el resto del set.
    _poligono(
        mascara,
        color,
        [
            (0.270, 0.925),
            (0.730, 0.925),
            (0.760, 0.948),
            (0.748, 0.962),
            (0.252, 0.962),
            (0.240, 0.948),
        ],
        S,
    )
    _elipse(mascara, color, 0.5, 0.958, 0.255, 0.012, S)


def _silueta_reina(mascara, color, S):
    perfil = [
        (0.842, 0.085),
        (0.815, 0.105),
        (0.770, 0.098),
        (0.710, 0.070),
        (0.650, 0.058),
        (0.590, 0.072),
        (0.535, 0.100),
        (0.480, 0.100),
        (0.440, 0.100),
    ]

    _poligono(mascara, color, _perfil_lados(perfil, 8), S)
    _elipse(mascara, color, 0.5, 0.440, 0.115, 0.024, S)
    pygame.draw.rect(
        mascara,
        color,
        _rect(0.5, 0.422, 0.070, 0.026, S),
    )

    # Banda de la corona.
    pygame.draw.rect(
        mascara,
        color,
        _rect(0.5, 0.370, 0.190, 0.045, S),
        border_radius=max(1, _px(0.018, S)),
    )

    _elipse(mascara, color, 0.5, 0.405, 0.190, 0.022, S)

    # Cinco puntas con bolas.
    puntas = [
        (0.500, 0.165, 0.024),
        (0.390, 0.200, 0.020),
        (0.610, 0.200, 0.020),
        (0.330, 0.240, 0.017),
        (0.670, 0.240, 0.017),
    ]

    for x, y, radio in puntas:
        _poligono(
            mascara,
            color,
            [
                (x - 0.045, 0.355),
                (x, y),
                (x + 0.045, 0.355),
            ],
            S,
        )
        _elipse(mascara, color, x, y, radio, radio, S)


def _silueta_rey(mascara, color, S):
    perfil = [
        (0.842, 0.090),
        (0.815, 0.110),
        (0.770, 0.103),
        (0.710, 0.075),
        (0.650, 0.062),
        (0.590, 0.076),
        (0.535, 0.105),
        (0.480, 0.105),
        (0.435, 0.105),
    ]

    _poligono(mascara, color, _perfil_lados(perfil, 8), S)
    _elipse(mascara, color, 0.5, 0.435, 0.120, 0.025, S)
    pygame.draw.rect(
        mascara,
        color,
        _rect(0.5, 0.418, 0.075, 0.026, S),
    )

    # Corona: banda con tres puntas y cruz central.
    _poligono(
        mascara,
        color,
        [
            (0.300, 0.410),
            (0.300, 0.345),
            (0.345, 0.275),
            (0.390, 0.345),
            (0.455, 0.345),
            (0.500, 0.260),
            (0.545, 0.345),
            (0.610, 0.345),
            (0.655, 0.275),
            (0.700, 0.345),
            (0.700, 0.410),
        ],
        S,
    )

    _elipse(mascara, color, 0.345, 0.275, 0.017, 0.017, S)
    _elipse(mascara, color, 0.655, 0.275, 0.017, 0.017, S)
    _elipse(mascara, color, 0.5, 0.400, 0.200, 0.022, S)

    # Cruz superior con remates.
    pygame.draw.rect(
        mascara,
        color,
        _rect(0.5, 0.180, 0.042, 0.100, S),
    )
    pygame.draw.rect(
        mascara,
        color,
        _rect(0.5, 0.150, 0.090, 0.026, S),
    )
    _poligono(
        mascara,
        color,
        [(0.470, 0.105), (0.500, 0.070), (0.530, 0.105)],
        S,
    )
    _poligono(
        mascara,
        color,
        [(0.425, 0.137), (0.400, 0.150), (0.425, 0.163)],
        S,
    )
    _poligono(
        mascara,
        color,
        [(0.575, 0.137), (0.600, 0.150), (0.575, 0.163)],
        S,
    )


_SILUETAS = {
    "P": _silueta_peon,
    "R": _silueta_torre,
    "B": _silueta_alfil,
    "N": _silueta_caballo,
    "Q": _silueta_reina,
    "K": _silueta_rey,
}


# ---------------------------------------------------------------------------
# Color, volumen y detalles
# ---------------------------------------------------------------------------


def _aplicar_gradiente(mascara, material, rango, S):
    capa = pygame.Surface((S, S), pygame.SRCALPHA)
    y0, y1 = rango

    for y in range(S):
        t = (y / max(1, S - 1) - y0) / max(0.001, y1 - y0)
        color = _color_gradiente(material, max(0.0, min(1.0, t)))
        pygame.draw.line(capa, (*color, 255), (0, y), (S, y))

    return _recortar(capa, mascara)


def _aplicar_luz_cilindrica(pieza, mascara, material, S):
    """Luz horizontal suave: brillo a la izquierda, sombra a la derecha."""

    luz = pygame.Surface((S, S), pygame.SRCALPHA)
    sombra = pygame.Surface((S, S), pygame.SRCALPHA)

    for x in range(S):
        u = x / max(1, S - 1)

        brillo = math.exp(-((u - 0.42) / 0.16) ** 2)
        especular = math.exp(-((u - 0.45) / 0.045) ** 2)
        oscuridad = math.exp(-((u - 0.63) / 0.16) ** 2)

        alpha_brillo = int(95 * brillo + 55 * especular)
        alpha_sombra = int(90 * oscuridad)

        if alpha_brillo > 1:
            pygame.draw.line(
                luz,
                (*material["brillo"], min(150, alpha_brillo)),
                (x, 0),
                (x, S),
            )

        if alpha_sombra > 1:
            pygame.draw.line(
                sombra,
                (*material["oscuro"], min(130, alpha_sombra)),
                (x, 0),
                (x, S),
            )

    pieza.blit(_recortar(luz, mascara), (0, 0))
    pieza.blit(_recortar(sombra, mascara), (0, 0))


def _aplicar_volumen(pieza, mascara, material, S):
    """Brillos suaves en las superficies superiores y oclusión."""

    luz = pygame.Surface((S, S), pygame.SRCALPHA)

    # Brillo superior de la base.
    _elipse(luz, (*material["brillo"], 55), 0.5, 0.846, 0.140, 0.010, S)
    _elipse(luz, (*material["brillo"], 40), 0.5, 0.872, 0.235, 0.008, S)

    # Brillo del pie.
    _elipse(luz, (*material["brillo"], 32), 0.5, 0.948, 0.200, 0.007, S)

    pieza.blit(_recortar(luz, mascara), (0, 0))

    oclusion = pygame.Surface((S, S), pygame.SRCALPHA)

    # Sombra bajo el toro y bajo el plinto.
    _elipse(oclusion, (*material["oscuro"], 45), 0.5, 0.884, 0.235, 0.010, S)
    _elipse(oclusion, (*material["oscuro"], 40), 0.5, 0.925, 0.270, 0.010, S)

    pieza.blit(_recortar(oclusion, mascara), (0, 0))


def _aplicar_bisel(pieza, mascara, color, material, S):
    """Bisel interior: luz en el borde izquierdo y sombra en el derecho."""

    mascara_px = pygame.mask.from_surface(mascara)

    # Silueta interior escalada: aproxima una erosión sin dependencias.
    factor = 0.972
    lado = max(1, int(S * factor))
    interior_sup = pygame.Surface((S, S), pygame.SRCALPHA)
    reducida = pygame.transform.smoothscale(mascara, (lado, lado))
    interior_sup.blit(reducida, ((S - lado) // 2, (S - lado) // 2))
    interior = pygame.mask.from_surface(interior_sup)

    borde = mascara_px.copy()
    borde.erase(interior, (0, 0))

    if borde.count() == 0:
        return

    borde_sup = borde.to_surface(
        setcolor=(255, 255, 255, 255),
        unsetcolor=(0, 0, 0, 0),
    )

    capa = pygame.Surface((S, S), pygame.SRCALPHA)

    for x in range(S):
        u = x / max(1, S - 1)

        if u < 0.45:
            color_borde = material["brillo"]
            alpha = int(95 * (1 - u / 0.45))
        else:
            color_borde = material["oscuro"]
            alpha = int(85 * ((u - 0.45) / 0.55))

        if alpha > 1:
            pygame.draw.line(
                capa,
                (*color_borde, min(140, alpha)),
                (x, 0),
                (x, S),
            )

    capa.blit(borde_sup, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pieza.blit(capa, (0, 0))


def _aplicar_detalles(pieza, mascara, tipo, color, material, S):
    detalle = pygame.Surface((S, S), pygame.SRCALPHA)

    oscuro = (*material["oscuro"], 130)
    tenue = (*material["oscuro"], 70)
    medio = (*material["oscuro"], 95)
    claro = (*material["brillo"], 95)

    # Base: toro y pie.
    _elipse(detalle, tenue, 0.5, 0.874, 0.225, 0.007, S)
    _elipse(detalle, claro, 0.5, 0.866, 0.225, 0.006, S)
    _linea(detalle, tenue, (0.245, 0.938), (0.755, 0.938), 0.008, S)
    _linea(detalle, claro, (0.255, 0.946), (0.745, 0.946), 0.006, S)

    if tipo == "P":
        _elipse(detalle, tenue, 0.5, 0.628, 0.145, 0.009, S)
        _elipse(detalle, claro, 0.5, 0.608, 0.140, 0.007, S)
        _elipse(detalle, (*material["brillo"], 70), 0.430, 0.420, 0.050, 0.038, S)

    elif tipo == "R":
        for x in (0.385, 0.615):
            _linea(detalle, tenue, (x, 0.460), (x, 0.790), 0.009, S)
            _linea(detalle, claro, (x - 0.012, 0.460), (x - 0.012, 0.790), 0.004, S)

        _linea(detalle, tenue, (0.300, 0.400), (0.700, 0.400), 0.010, S)
        _linea(detalle, claro, (0.305, 0.388), (0.695, 0.388), 0.007, S)
        _linea(detalle, tenue, (0.280, 0.320), (0.720, 0.320), 0.008, S)

        for x in (0.330, 0.500, 0.670):
            _linea(detalle, claro, (x, 0.240), (x, 0.300), 0.006, S)

    elif tipo == "B":
        # Borde iluminado del ojo de cerradura.
        _linea(
            detalle,
            (*material["brillo"], 110),
            (0.470, 0.238),
            (0.470, 0.342),
            0.005,
            S,
        )
        _linea(detalle, tenue, (0.350, 0.330), (0.650, 0.330), 0.007, S)
        _elipse(detalle, (*material["brillo"], 80), 0.492, 0.168, 0.010, 0.010, S)

    elif tipo == "N":
        # Ojo, ollar y boca del caballo clásico.
        _elipse(detalle, (*material["oscuro"], 235), 0.351, 0.380, 0.012, 0.012, S)
        _elipse(detalle, (*material["brillo"], 150), 0.346, 0.374, 0.004, 0.004, S)
        _elipse(detalle, (*material["oscuro"], 175), 0.266, 0.628, 0.009, 0.006, S)
        _linea(
            detalle,
            (*material["oscuro"], 150),
            (0.245, 0.634),
            (0.300, 0.644),
            0.007,
            S,
        )
        _linea(
            detalle,
            (*material["oscuro"], 55),
            (0.250, 0.620),
            (0.300, 0.585),
            0.006,
            S,
        )

        # Melena: líneas suaves sobre el borde posterior.
        for indice in range(4):
            x = 0.545 + indice * 0.050
            y = 0.405 + indice * 0.090
            _linea(
                detalle,
                (*material["oscuro"], 50),
                (x, y),
                (x + 0.030, y + 0.080),
                0.007,
                S,
            )

    elif tipo == "Q":
        _elipse(detalle, tenue, 0.5, 0.445, 0.115, 0.010, S)
        _elipse(detalle, claro, 0.5, 0.408, 0.190, 0.008, S)
        _linea(detalle, tenue, (0.310, 0.360), (0.690, 0.360), 0.009, S)

        for x, y in (
            (0.500, 0.165),
            (0.390, 0.200),
            (0.610, 0.200),
            (0.330, 0.240),
            (0.670, 0.240),
        ):
            _elipse(detalle, (*material["brillo"], 110), x - 0.007, y - 0.007, 0.007, 0.007, S)
            _linea(detalle, tenue, (x, y + 0.022), (x, 0.350), 0.009, S)

    elif tipo == "K":
        _elipse(detalle, tenue, 0.5, 0.440, 0.150, 0.010, S)
        _elipse(detalle, claro, 0.5, 0.402, 0.200, 0.008, S)
        _linea(detalle, tenue, (0.300, 0.405), (0.700, 0.405), 0.009, S)

        # Brillo de la cruz.
        _linea(detalle, claro, (0.462, 0.080), (0.462, 0.265), 0.007, S)
        _linea(detalle, claro, (0.420, 0.153), (0.580, 0.153), 0.007, S)

        for x, y in ((0.345, 0.275), (0.655, 0.275)):
            _elipse(detalle, (*material["brillo"], 90), x - 0.005, y - 0.005, 0.005, 0.005, S)

    pieza.blit(_recortar(detalle, mascara), (0, 0))


def _aplicar_contorno(pieza, mascara, color, material, S):
    contorno = pygame.mask.from_surface(mascara).outline()

    if not contorno:
        return

    if color == "b":
        pygame.draw.lines(
            pieza,
            (*material["rim"], 220),
            True,
            contorno,
            max(2, SUPERMUESTREO + 2),
        )

    pygame.draw.lines(
        pieza,
        (*material["oscuro"], 255),
        True,
        contorno,
        max(2, SUPERMUESTREO - 1),
    )


def _aplicar_fieltro(pieza, mascara, S, caja):
    """Añade la franja de fieltro verde de la base."""

    capa = pygame.Surface((S, S), pygame.SRCALPHA)
    y_base = caja.bottom / S

    for desplazamiento, color in (
        (0.010, (38, 66, 48)),
        (0.005, (60, 92, 66)),
    ):
        radio_x = 0.245
        radio_y = 0.007
        pygame.draw.ellipse(
            capa,
            (*color, 255),
            pygame.Rect(
                int((0.5 - radio_x) * S),
                int((y_base - desplazamiento - radio_y) * S),
                max(1, int(2 * radio_x * S)),
                max(1, int(2 * radio_y * S)),
            ),
        )

    capa = _recortar(capa, mascara)
    pieza.blit(capa, (0, 0))


def _aplicar_sombra_contacto(pieza, S):
    final = pygame.Surface((S, S), pygame.SRCALPHA)

    for indice in range(3):
        radio_x = 0.245 - indice * 0.020
        radio_y = 0.020 - indice * 0.003
        _elipse(
            final,
            (55, 40, 25, 11),
            0.5,
            0.966,
            radio_x,
            radio_y,
            S,
        )

    final.blit(pieza, (0, 0))
    return final


# ---------------------------------------------------------------------------
# API pública
# ---------------------------------------------------------------------------


@lru_cache(maxsize=64)
def superficie_pieza(codigo, tamano):
    """Devuelve una Surface transparente con la pieza solicitada.

    ``codigo`` debe ser uno de ``wK``, ``wQ``, ``wR``, ``wB``, ``wN``,
    ``wP``, ``bK``, ``bQ``, ``bR``, ``bB``, ``bN`` o ``bP``.
    ``tamano`` es el lado de la Surface cuadrada resultante.
    """

    if codigo not in _CODIGOS_VALIDOS:
        raise ValueError(f"Código de pieza no válido: {codigo!r}")

    tamano = int(tamano)

    if tamano < 8:
        raise ValueError("El tamaño de la pieza debe ser al menos 8 px")

    color = codigo[0]
    tipo = codigo[1]

    S = tamano * SUPERMUESTREO
    material = _MATERIALES[color]

    mascara = pygame.Surface((S, S), pygame.SRCALPHA)
    blanco = (255, 255, 255, 255)

    if tipo != "N":
        _silueta_base(mascara, blanco, S)
    _SILUETAS[tipo](mascara, blanco, S)

    pieza = _aplicar_gradiente(
        mascara,
        material,
        _RANGOS[tipo],
        S,
    )

    _aplicar_luz_cilindrica(pieza, mascara, material, S)
    _aplicar_volumen(pieza, mascara, material, S)
    _aplicar_bisel(pieza, mascara, color, material, S)
    _aplicar_detalles(pieza, mascara, tipo, color, material, S)
    _aplicar_contorno(pieza, mascara, color, material, S)

    caja = mascara.get_bounding_rect(min_alpha=10)
    _aplicar_fieltro(pieza, mascara, S, caja)

    pieza = _aplicar_sombra_contacto(pieza, S)

    return pygame.transform.smoothscale(pieza, (tamano, tamano))


def limpiar_cache():
    """Vacía la caché de superficies de piezas."""
    superficie_pieza.cache_clear()
