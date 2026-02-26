import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import sys
import math
import random
import numpy as np

from constantes import ANCHO_VENTANA, ALTO_VENTANA, SENSIBILIDAD_MOUSE, DISTANCIA_VISION, BATERIA_DRON, TITULO_SIMULADOR, obtener_ruta_recurso
import graficos
from entidades import Dron, Lluvia
from escenario import generar_escenario
from integracion_telegram import generar_reporte, enviar_alerta_telegram

pygame.init()
glutInit(sys.argv)
pygame.display.set_caption(TITULO_SIMULADOR)
pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA), DOUBLEBUF | OPENGL)
pygame.mouse.set_visible(False)
pygame.event.set_grab(True)

glEnable(GL_DEPTH_TEST)
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)
glEnable(GL_COLOR_MATERIAL)

glHint(GL_PERSPECTIVE_CORRECTION_HINT, GL_NICEST)

pygame.mixer.init()
try:
    ruta_sonido = obtener_ruta_recurso('sirena.wav')
    sonido_sirena = pygame.mixer.Sound(ruta_sonido)
except:
    sonido_sirena = None

graficos.inicializar_recursos()

texturas_archivos = {
    'pared': 'texturaPared',
    'suelo': 'texturaSuelo',
    'cielo_noche': 'texturaCielo',
    'cielo_dia': 'texturaCieloDia',
    'cielo_tarde': 'texturaCieloTarde',
    'metal': 'texturaMetal',
    'pista': 'texturaPista',
    'comisaria': 'texturaComisaria'
}

for k, v in texturas_archivos.items():
    graficos.texturas[k] = graficos.cargar_textura(f"{v}.jpg")
    
graficos.texturas['ventanas'] = graficos.generar_textura_ventanas()

(edificios, puntos, npcs, senales, arboles, coches, semaforos, mcols, mfilas, 
 mtc, mxo, mzi, p_x, p_z, d_h, d_v, inters, comisaria_pos, grid) = generar_escenario()

lista_entorno_estatico = glGenLists(1)
glNewList(lista_entorno_estatico, GL_COMPILE)
graficos.dibujar_piso_texturizado()
graficos.dibujar_pistas(mcols, mfilas, mtc, mxo, mzi, p_x, p_z, d_h, d_v)

for e in edificios:
    e.dibujar()
for a in arboles:
    a.dibujar()
for s in senales:
    s.dibujar()
for s in semaforos:
    s.dibujar_poste()

glEndList()

def ejecutar_simulador(edificios, puntos, npcs, senales, arboles, coches, semaforos, mcols, mfilas, mtc, mxo, mzi, p_x, p_z, d_h, d_v, inters, comisaria_pos, grid, lista_entorno_estatico):
    dron = Dron(comisaria_pos if comisaria_pos else [0, 10, 0])
    lluvia = Lluvia()
    dron.npcs_totales = len([n for n in npcs if n.tipo in ['normal', 'ladron']])
    dron.ladrones_totales = len([n for n in npcs if n.tipo == 'ladron'])

    rot_camara_menu = 0.0
    rot = 0
    pitch = 0
    dist = 7.0
    clk = pygame.time.Clock()
    
    estado_simulador = "MENU"
    mostrar_manual = False
    reporte_enviado = False
    run = True
    ops = []
    
    camara_fpv = False
    climas = ['noche', 'dia', 'tarde']
    idx_clima = 0
    graficos.aplicar_clima(climas[idx_clima])

    while run:
        mx, my_pygame = pygame.mouse.get_pos()
        my = ALTO_VENTANA - my_pygame
        click = False

        for e in pygame.event.get():
            if e.type == QUIT:
                run = False
            if e.type == KEYDOWN:
                if e.key == K_ESCAPE:
                    if estado_simulador == "MENU":
                        if mostrar_manual:
                            mostrar_manual = False
                        else:
                            run = False
                    elif estado_simulador in ["PATRULLAJE", "HISTORIAL", "REPORTE"]:
                        estado_simulador = "MENU"
                if e.key == K_r and estado_simulador == "PATRULLAJE":
                    (edificios, puntos, npcs, senales, arboles, coches, semaforos, mcols, mfilas, mtc, mxo, mzi, p_x, p_z, d_h, d_v, inters, comisaria_pos, grid) = generar_escenario()
                    glNewList(lista_entorno_estatico, GL_COMPILE)
                    graficos.dibujar_piso_texturizado()
                    graficos.dibujar_pistas(mcols, mfilas, mtc, mxo, mzi, p_x, p_z, d_h, d_v)
                    for edif in edificios: edif.dibujar()
                    for a in arboles: a.dibujar()
                    for s in senales: s.dibujar()
                    for s in semaforos: s.dibujar_poste()
                    glEndList()
                    dron = Dron(comisaria_pos if comisaria_pos else [0, 10, 0])
                    dron.npcs_totales = len([n for n in npcs if n.tipo in ['normal', 'ladron']])
                    dron.ladrones_totales = len([n for n in npcs if n.tipo == 'ladron'])
                    dron.tiempo_inicio = pygame.time.get_ticks()
                    rot = 0
                    pitch = 0
                    camara_fpv = False
                if e.key == K_v and estado_simulador == "PATRULLAJE":
                    camara_fpv = not camara_fpv
                if e.key == K_t and estado_simulador == "PATRULLAJE":
                    idx_clima = (idx_clima + 1) % len(climas)
                    graficos.aplicar_clima(climas[idx_clima])
            if e.type == MOUSEBUTTONDOWN:
                if e.button == 1:
                    click = True
                elif e.button == 4 and estado_simulador == "PATRULLAJE" and not camara_fpv:
                    dist = max(3.0, dist - 0.5)
                elif e.button == 5 and estado_simulador == "PATRULLAJE" and not camara_fpv:
                    dist = min(15.0, dist + 0.5)

        if estado_simulador == "MENU":
            pygame.mouse.set_visible(True)
            pygame.event.set_grab(False)
            rot_camara_menu += 0.2
            
            if click:
                if mostrar_manual:
                    if graficos.BOTON_X <= mx <= graficos.BOTON_X + graficos.BOTON_ANCHO and graficos.BOTON_Y_4 <= my <= graficos.BOTON_Y_4 + graficos.BOTON_ALTO:
                        mostrar_manual = False
                else:
                    if graficos.BOTON_X <= mx <= graficos.BOTON_X + graficos.BOTON_ANCHO:
                        if graficos.BOTON_Y_1 <= my <= graficos.BOTON_Y_1 + graficos.BOTON_ALTO:
                            (edificios, puntos, npcs, senales, arboles, coches, semaforos, mcols, mfilas, mtc, mxo, mzi, p_x, p_z, d_h, d_v, inters, comisaria_pos, grid) = generar_escenario()
                            glNewList(lista_entorno_estatico, GL_COMPILE)
                            graficos.dibujar_piso_texturizado()
                            graficos.dibujar_pistas(mcols, mfilas, mtc, mxo, mzi, p_x, p_z, d_h, d_v)
                            for edif in edificios: edif.dibujar()
                            for a in arboles: a.dibujar()
                            for s in senales: s.dibujar()
                            for s in semaforos: s.dibujar_poste()
                            glEndList()
                            
                            dron = Dron(comisaria_pos if comisaria_pos else [0, 10, 0])
                            dron.npcs_totales = len([n for n in npcs if n.tipo in ['normal', 'ladron']])
                            dron.ladrones_totales = len([n for n in npcs if n.tipo == 'ladron'])
                            dron.tiempo_inicio = pygame.time.get_ticks()
                            reporte_enviado = False
                            rot = 0
                            pitch = 0
                            camara_fpv = False
                            estado_simulador = "PATRULLAJE"
                        elif graficos.BOTON_Y_2 <= my <= graficos.BOTON_Y_2 + graficos.BOTON_ALTO:
                            estado_simulador = "HISTORIAL"
                        elif graficos.BOTON_Y_3 <= my <= graficos.BOTON_Y_3 + graficos.BOTON_ALTO:
                            mostrar_manual = True
                        elif graficos.BOTON_Y_4 <= my <= graficos.BOTON_Y_4 + graficos.BOTON_ALTO:
                            run = False
                            
        elif estado_simulador == "PATRULLAJE":
            pygame.mouse.set_visible(False)
            pygame.event.set_grab(True)
            
            mx_rel, my_rel = pygame.mouse.get_rel()
            rot -= mx_rel * SENSIBILIDAD_MOUSE
            pitch -= my_rel * SENSIBILIDAD_MOUSE
            pitch = max(-75.0, min(75.0, pitch))

            k = pygame.key.get_pressed()
            ind = [0, 0, 0]
            
            if k[K_w]: ind[2] = 1
            if k[K_s]: ind[2] = -1
            if k[K_d]: ind[0] = 1
            if k[K_a]: ind[0] = -1
            if k[K_SPACE]: ind[1] = 1
            if k[K_LSHIFT]: ind[1] = -1
            
            if k[K_e] and dron.alerta_activa:
                av_cops = [n for n in npcs if n.tipo == 'policia' and n.estado_policia == 'base']
                for lad in dron.lads_to_arrest:
                    if not lad.capturado and av_cops:
                        cop = av_cops.pop(0)
                        cop.estado_policia = 'arresting'
                        cop.pos[0] = lad.pos[0] + random.uniform(-1.5, 1.5)
                        cop.pos[2] = lad.pos[2] + random.uniform(-1.5, 1.5)
                        lad.capturado = True
                        lad.velocidad = np.array([0.0, 0.0, 0.0])
                        cop.velocidad = np.array([0.0, 0.0, 0.0])
                        cop.target_npc = lad
                        dron.ladrones_arrestados += 1
                        t_arr = (pygame.time.get_ticks() - dron.tiempo_inicio) / 1000.0
                        dron.registro_arrestos.append({'sector': dron.ultimo_sector_alerta, 'x': lad.pos[0], 'z': lad.pos[2], 't': t_arr})
                        
                dron.lads_to_arrest = []
                dron.mensaje_hud = "¡SITUACIÓN CONTROLADA!"
                dron.tiempo_mensaje = 120
                dron.tipo_alerta = ""
                dron.alerta_activa = False
                
                if sonido_sirena:
                    for _ in range(3):
                        sonido_sirena.play()
                        
            dron.actualizar(ind, rot, edificios, puntos, npcs)
            
            mensaje_prox = ""
            menor_dist = 10.0
            tipo_obs = ""
            
            if dron.posicion[1] < menor_dist:
                menor_dist = dron.posicion[1]
                cx = int(round((dron.posicion[0] - mxo) / mtc))
                cz = int(round((mzi - dron.posicion[2]) / mtc))
                if 0 <= cx < mcols and 0 <= cz < mfilas:
                    tipo_suelo = grid[cz][cx]
                    if tipo_suelo == 'K':
                        tipo_obs = "Parque"
                    elif tipo_suelo == 'P':
                        tipo_obs = "Pista"
                    else:
                        tipo_obs = "Suelo"
                else:
                    tipo_obs = "Suelo"
                
            for edif in edificios:
                dx = max(edif.min_x - dron.posicion[0], 0.0, dron.posicion[0] - edif.max_x)
                dz = max(edif.min_z - dron.posicion[2], 0.0, dron.posicion[2] - edif.max_z)
                
                if dx == 0 and dz == 0:
                    dist_techo = dron.posicion[1] - edif.techo_y
                    if edif.es_comisaria:
                        if 0 < dist_techo < 10.0 and dron.velocidad[1] < -0.01:
                            mensaje_prox = "Aviso: Aterrizando en la Central."
                            menor_dist = dist_techo
                            tipo_obs = "Central"
                    else:
                        if 0 < dist_techo < menor_dist:
                            menor_dist = dist_techo
                            tipo_obs = "Techo"
                else:
                    if dron.posicion[1] < edif.techo_y + 1.5:
                        dist_pared = math.hypot(dx, dz)
                        if dist_pared < menor_dist:
                            menor_dist = dist_pared
                            tipo_obs = "Pared"
                            
            if not mensaje_prox and tipo_obs:
                mensaje_prox = f"Aviso: {tipo_obs} a {menor_dist:.1f} metros."
                
            if mensaje_prox:
                if dron.tiempo_mensaje <= 0 or dron.mensaje_hud.startswith("Aviso:"):
                    dron.mensaje_hud = mensaje_prox
                    dron.tipo_alerta = tipo_obs
                    dron.dist_alerta = menor_dist
                    dron.tiempo_mensaje = 2
            else:
                if dron.mensaje_hud.startswith("Aviso:"):
                    dron.mensaje_hud = ""
                    dron.tipo_alerta = ""
            
            for n in npcs: n.actualizar(dron.posicion, dron.alerta_activa)
            for c in coches: c.actualizar(semaforos, coches, inters)
            for s in semaforos: s.actualizar()
            
            if dron.estado != "EN_MISION":
                estado_simulador = "REPORTE"
                
        elif estado_simulador == "REPORTE":
            pygame.mouse.set_visible(True)
            pygame.event.set_grab(False)
            
            if not reporte_enviado:
                dron.bateria_consumida = BATERIA_DRON - dron.bateria
                ops.append({'exito': dron.estado == "MISION_COMPLETA", 't': dron.tiempo_final})
                if dron.estado == "MISION_COMPLETA":
                    generar_reporte(dron, len(puntos))
                else:
                    enviar_alerta_telegram(dron.estado, dron.posicion[0], dron.posicion[2])
                reporte_enviado = True
                
            if click:
                if graficos.BOTON_X <= mx <= graficos.BOTON_X + graficos.BOTON_ANCHO and graficos.BOTON_Y_3 <= my <= graficos.BOTON_Y_3 + graficos.BOTON_ALTO:
                    estado_simulador = "MENU"
                    
        elif estado_simulador == "HISTORIAL":
            pygame.mouse.set_visible(True)
            pygame.event.set_grab(False)
            if click:
                if graficos.BOTON_X <= mx <= graficos.BOTON_X + graficos.BOTON_ANCHO and graficos.BOTON_Y_4 <= my <= graficos.BOTON_Y_4 + graficos.BOTON_ALTO:
                    estado_simulador = "MENU"

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(60, ANCHO_VENTANA / ALTO_VENTANA, 1.0, 5000.0)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
        if estado_simulador in ["MENU", "HISTORIAL"]:
            r_menu = math.radians(rot_camara_menu)
            c_x = (comisaria_pos[0] if comisaria_pos else 0) + math.sin(r_menu) * 60
            c_y = 25
            c_z = (comisaria_pos[2] if comisaria_pos else 0) + math.cos(r_menu) * 60
            gluLookAt(c_x, c_y, c_z, comisaria_pos[0] if comisaria_pos else 0, 5, comisaria_pos[2] if comisaria_pos else 0, 0, 1, 0)
        else:
            r = math.radians(rot)
            p = math.radians(pitch)
            if camara_fpv:
                cam_x = dron.posicion[0] + dron.ruido_camara[0]
                cam_y = dron.posicion[1] + 0.2 + dron.ruido_camara[1]
                cam_z = dron.posicion[2]
                look_x = cam_x - math.sin(r) * math.cos(p) * 10
                look_y = cam_y + math.sin(p) * 10
                look_z = cam_z - math.cos(r) * math.cos(p) * 10
                gluLookAt(cam_x, cam_y, cam_z, look_x, look_y, look_z, 0, 1, 0)
            else:
                cam_x = dron.posicion[0] + math.sin(r) * math.cos(p) * dist + dron.ruido_camara[0]
                cam_y = dron.posicion[1] - math.sin(p) * dist + 4 + dron.ruido_camara[1]
                cam_z = dron.posicion[2] + math.cos(r) * math.cos(p) * dist
                gluLookAt(cam_x, max(0.2, cam_y), cam_z, dron.posicion[0], dron.posicion[1], dron.posicion[2], 0, 1, 0)
            
        graficos.dibujar_skybox([c_x, c_y, c_z] if estado_simulador in ["MENU", "HISTORIAL"] else [cam_x, cam_y, cam_z])
        glCallList(lista_entorno_estatico)
        
        for p in puntos: p.dibujar_dinamico()
        for s in semaforos: s.dibujar_luces()
        for c in coches:
            if estado_simulador in ["MENU", "HISTORIAL"] or math.hypot(c.pos[0] - dron.posicion[0], c.pos[2] - dron.posicion[2]) < DISTANCIA_VISION:
                c.dibujar()
        for n in npcs:
            if n.tipo == 'policia' and n.estado_policia == 'base': continue
            if estado_simulador in ["MENU", "HISTORIAL"] or math.hypot(n.pos[0] - dron.posicion[0], n.pos[2] - dron.posicion[2]) < DISTANCIA_VISION:
                n.dibujar()
                
        if estado_simulador in ["PATRULLAJE", "REPORTE"]:
            if climas[idx_clima] == 'noche':
                lluvia.actualizar([cam_x, cam_y, cam_z])
                lluvia.dibujar()
            if not camara_fpv:
                dron.dibujar(edificios)
            
        if estado_simulador == "MENU":
            graficos.dibujar_menu_principal(mx, my, mostrar_manual)
        elif estado_simulador == "PATRULLAJE":
            graficos.dibujar_hud_patrullaje(dron, len(puntos), grid, mcols, mfilas, mtc, mxo, mzi, npcs, puntos)
        elif estado_simulador == "REPORTE":
            graficos.dibujar_pantalla_reporte(dron, len(puntos), mx, my)
        elif estado_simulador == "HISTORIAL":
            graficos.dibujar_historial_misiones(ops, mx, my)
            
        pygame.display.flip()
        clk.tick(60)

    pygame.quit()

ejecutar_simulador(edificios, puntos, npcs, senales, arboles, coches, semaforos, mcols, mfilas, mtc, mxo, mzi, p_x, p_z, d_h, d_v, inters, comisaria_pos, grid, lista_entorno_estatico)