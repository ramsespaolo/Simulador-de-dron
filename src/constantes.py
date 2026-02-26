import sys
import os

def obtener_ruta_recurso(ruta_relativa):
    try:
        ruta_base = sys._MEIPASS
    except Exception:
        ruta_base = os.path.abspath(".")
    return os.path.join(ruta_base, ruta_relativa)

TITULO_SIMULADOR = "Simulador de Vigilancia Ciudadana por Dron"
ANCHO_VENTANA = 1600
ALTO_VENTANA = 900

SENSIBILIDAD_MOUSE = 0.2
FRICCION_AIRE = 0.92
ACELERACION = 0.15
GRAVEDAD = 0.015
VELOCIDAD_MAXIMA = 5
DISTANCIA_VISION = 500.0
BATERIA_DRON = 500

COLOR_MUNI_FONDO = (0.0, 0.1, 0.2, 0.9)
COLOR_MUNI_BOTON = (0.05, 0.2, 0.4, 1.0)
COLOR_MUNI_HOVER = (0.1, 0.3, 0.6, 1.0)
COLOR_MUNI_TEXTO = (1.0, 1.0, 1.0)
COLOR_MUNI_ALERTA = (0.8, 0.1, 0.1, 1.0)
COLOR_MUNI_EXITO = (0.1, 0.6, 0.2, 1.0)

BOTON_ANCHO = 450
BOTON_ALTO = 60
BOTON_X = (ANCHO_VENTANA - BOTON_ANCHO) / 2
BOTON_Y_1 = ALTO_VENTANA / 2
BOTON_Y_2 = (ALTO_VENTANA / 2) - 80
BOTON_Y_3 = (ALTO_VENTANA / 2) - 160
BOTON_Y_4 = (ALTO_VENTANA / 2) - 240