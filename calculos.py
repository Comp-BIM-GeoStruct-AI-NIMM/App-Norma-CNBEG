import math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.prepared import prep
from sklearn.cluster import KMeans

# ======================================================
# TABLAS NBEG
# ======================================================
TABLA_2_DISTANCIAS = {
    'T-1': 30.0,
    'T-2': 25.0,
    'T-3': 20.0
}

TABLA_3_MINIMOS = {
    'C-1': 2,
    'C-2': 2,
    'C-3': 2,
    'C-4a': 3,
    'C-4b': 3,
    'C-4c': 3
}

FACTOR_CANDIDATOS = 20
LOTE_PUNTOS = 2000
MAX_INTENTOS = 40


def procesar_geometria_norma(
    vertices_poligono,
    cod_edificacion,
    cod_terreno,
    n_c5=0,
    callback=None
):
    try:
        # -------------------------
        # 1. POLÍGONO
        # -------------------------
        poligono = Polygon(vertices_poligono)
        if not poligono.is_valid:
            poligono = poligono.buffer(0)

        if not poligono.is_valid:
            return {"error": "Geometría inválida"}

        area = poligono.area

        # -------------------------
        # 2. NORMA
        # -------------------------
        tipo_obra = cod_edificacion.split()[0]
        tipo_suelo = cod_terreno.split()[0]

        Dmax = TABLA_2_DISTANCIAS[tipo_suelo]
        radio = Dmax / 2
        area_inf = math.pi * radio ** 2
        N_area = math.ceil(area / area_inf)

        if tipo_obra == "C-5":
            if n_c5 <= 0:
                return {"error": "Debe definir N mínimo para C-5"}
            N_min = n_c5
            fuente = "Responsable Técnico (C-5)"
        else:
            N_min = TABLA_3_MINIMOS[tipo_obra]
            fuente = "Tabla 3 NBEG"

        N_final = max(N_min, N_area)

        if callback:
            callback(10)

        # -------------------------
        # 3. K-MEANS
        # -------------------------
        puntos = generar_puntos(poligono, N_final, callback)

        # -------------------------
        # 4. TEXTO
        # -------------------------
        texto = (
            f"Área del terreno: {area:,.2f} m²\n"
            f"Tip de edificación (Véase Tabla 1): {tipo_obra}\n"
            f"Tipo de terreno (Véase Tabla 2): {tipo_suelo}\n"
            f"Distancia máxima entre sondeos de exploración: {Dmax} m\n"
            f"Radio de influencia: {radio} m\n"
            f"Número de sondeos minimos (Véase la Tabla 3): {N_min}\n"
            f"Número de sondeos mínimos requeridos: {N_final}"
        )

        return {
            "poligono": poligono,
            "puntos": puntos,
            "radio": radio,
            "texto": texto
        }

    except Exception as e:
        return {"error": str(e)}


def generar_puntos(poligono, n, callback=None):

    prep_poly = prep(poligono)
    minx, miny, maxx, maxy = poligono.bounds

    candidatos = []
    intentos = 0

    while len(candidatos) < n * FACTOR_CANDIDATOS and intentos < MAX_INTENTOS:
        xs = np.random.uniform(minx, maxx, LOTE_PUNTOS)
        ys = np.random.uniform(miny, maxy, LOTE_PUNTOS)

        nuevos = [
            [x, y] for x, y in zip(xs, ys)
            if prep_poly.contains(Point(x, y))
        ]

        candidatos.extend(nuevos)
        intentos += 1

        if callback:
            avance = 10 + int(70 * len(candidatos) / (n * FACTOR_CANDIDATOS))
            callback(min(avance, 80))

    if not candidatos:
        return [poligono.centroid]

    datos = np.array(candidatos[:n * FACTOR_CANDIDATOS])

    if callback:
        callback(90)

    kmeans = KMeans(
        n_clusters=n,
        n_init=1,
        max_iter=50,
        random_state=42
    ).fit(datos)

    if callback:
        callback(100)

    return [Point(p) for p in kmeans.cluster_centers_]
