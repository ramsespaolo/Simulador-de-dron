import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import random
import math
from constantes import ANCHO_VENTANA, ALTO_VENTANA, BATERIA_DRON, COLOR_MUNI_ALERTA, COLOR_MUNI_BOTON, COLOR_MUNI_EXITO, COLOR_MUNI_FONDO, COLOR_MUNI_HOVER, COLOR_MUNI_TEXTO, BOTON_ALTO, BOTON_ANCHO, BOTON_X, BOTON_Y_1, BOTON_Y_2, BOTON_Y_3, BOTON_Y_4, obtener_ruta_recurso

pygame.font.init()
FONT_PEQUENA = pygame.font.SysFont("Arial", 16, bold=True)
FONT_GRANDE = pygame.font.SysFont("Arial", 32, bold=True)

texturas = {}
cubo_optimizado = None
quadric_comun = None

class CuboVBO:
    def __init__(self):
        vertices = [
            -0.5, -0.5,  0.5,   0.5, -0.5,  0.5,   0.5,  0.5,  0.5,  -0.5,  0.5,  0.5,
            -0.5, -0.5, -0.5,  -0.5,  0.5, -0.5,   0.5,  0.5, -0.5,   0.5, -0.5, -0.5,
            -0.5, -0.5, -0.5,  -0.5, -0.5,  0.5,  -0.5,  0.5,  0.5,  -0.5,  0.5, -0.5,
             0.5, -0.5, -0.5,   0.5,  0.5, -0.5,   0.5,  0.5,  0.5,   0.5, -0.5,  0.5,
            -0.5,  0.5, -0.5,  -0.5,  0.5,  0.5,   0.5,  0.5,  0.5,   0.5,  0.5, -0.5,
            -0.5, -0.5, -0.5,   0.5, -0.5, -0.5,   0.5, -0.5,  0.5,  -0.5, -0.5,  0.5 
        ]
        normales = [
             0, 0, 1,  0, 0, 1,  0, 0, 1,  0, 0, 1,
             0, 0,-1,  0, 0,-1,  0, 0,-1,  0, 0,-1,
            -1, 0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0,
             1, 0, 0,  1, 0, 0,  1, 0, 0,  1, 0, 0,
             0, 1, 0,  0, 1, 0,  0, 1, 0,  0, 1, 0,
             0,-1, 0,  0,-1, 0,  0,-1, 0,  0,-1, 0
        ]
        self.data_vert = np.array(vertices, dtype=np.float32)
        self.data_norm = np.array(normales, dtype=np.float32)
        self.vbo_vert = glGenBuffers(1)
        self.vbo_norm = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo_vert)
        glBufferData(GL_ARRAY_BUFFER, self.data_vert.nbytes, self.data_vert, GL_STATIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo_norm)
        glBufferData(GL_ARRAY_BUFFER, self.data_norm.nbytes, self.data_norm, GL_STATIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER, 0) 

    def dibujar(self, tamano=1.0):
        glPushMatrix()
        glScalef(tamano, tamano, tamano)
        glEnableClientState(GL_VERTEX_ARRAY)
        glEnableClientState(GL_NORMAL_ARRAY)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo_vert)
        glVertexPointer(3, GL_FLOAT, 0, None)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo_norm)
        glNormalPointer(GL_FLOAT, 0, None)
        glDrawArrays(GL_QUADS, 0, 24)
        glDisableClientState(GL_VERTEX_ARRAY)
        glDisableClientState(GL_NORMAL_ARRAY)
        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glPopMatrix()

def inicializar_recursos():
    global cubo_optimizado, quadric_comun
    cubo_optimizado = CuboVBO()
    quadric_comun = gluNewQuadric()
    gluQuadricTexture(quadric_comun, GL_TRUE)

def generar_textura_ventanas():
    ancho = 512
    alto = 512
    data = np.full((alto, ancho, 3), 15, dtype=np.uint8)
    cols_v = 4
    filas_v = 8
    ancho_ventana = (ancho // cols_v) - 12
    alto_ventana = (alto // filas_v) - 15
    margen_x = ancho // cols_v
    margen_y = alto // filas_v
    
    for y in range(0, filas_v):
        for x in range(0, cols_v):
            px = x * margen_x + 6
            py = y * margen_y + 7
            
            if random.random() > 0.65:
                if random.random() > 0.3:
                    r = 255
                    g = random.randint(200, 240)
                    b = random.randint(100, 150)
                else:
                    r = random.randint(200, 220)
                    g = random.randint(230, 255)
                    b = 255
                    
                ventana = np.zeros((alto_ventana, ancho_ventana, 3), dtype=np.uint8)
                ventana[:, :] = [r, g, b]
                ruido = np.random.randint(-40, 40, (alto_ventana, ancho_ventana, 3))
                ventana = np.clip(ventana + ruido, 0, 255).astype(np.uint8)
                data[py:py+alto_ventana, px:px+ancho_ventana] = ventana
            else:
                ventana = np.zeros((alto_ventana, ancho_ventana, 3), dtype=np.uint8)
                for i in range(alto_ventana):
                    c = 10 + (i / alto_ventana) * 25
                    ventana[i, :] = [c * 0.6, c * 0.6, c]
                data[py:py+alto_ventana, px:px+ancho_ventana] = ventana
                
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    gluBuild2DMipmaps(GL_TEXTURE_2D, GL_RGB, ancho, alto, GL_RGB, GL_UNSIGNED_BYTE, data.tobytes())
    return tex_id

def cargar_textura(nombre_archivo):
    try:
        ruta_absoluta = obtener_ruta_recurso(nombre_archivo)
        surf = pygame.image.load(ruta_absoluta)
        surf = pygame.transform.smoothscale(surf, (512, 512))
        data = pygame.image.tostring(surf, "RGBA", 1)
        w = surf.get_width()
        h = surf.get_height()
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
        gluBuild2DMipmaps(GL_TEXTURE_2D, GL_RGBA, w, h, GL_RGBA, GL_UNSIGNED_BYTE, data)
        return tex_id
    except Exception as e:
        pass
        return None

def escribir_texto(x, y, texto, color=(1, 1, 1), grande=False):
    fuente = FONT_GRANDE if grande else FONT_PEQUENA
    color_rgb = (int(color[0] * 255), int(color[1] * 255), int(color[2] * 255))
    text_surface = fuente.render(texto, True, color_rgb)
    text_data = pygame.image.tostring(text_surface, "RGBA", True)
    width = text_surface.get_width()
    height = text_surface.get_height()
    tex_id = glGenTextures(1)
    
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, text_data)
    
    glEnable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    glPushMatrix()
    glTranslatef(x, y, 0)
    glColor3f(1, 1, 1)
    
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0)
    glVertex2f(0, 0)
    glTexCoord2f(1, 0)
    glVertex2f(width, 0)
    glTexCoord2f(1, 1)
    glVertex2f(width, height)
    glTexCoord2f(0, 1)
    glVertex2f(0, height)
    glEnd()
    
    glPopMatrix()
    glDeleteTextures([tex_id])
    glDisable(GL_BLEND)

def escribir_texto_centrado(y, texto, color=(1, 1, 1), grande=False):
    viewport = glGetIntegerv(GL_VIEWPORT)
    ancho_pantalla = viewport[2]
    fuente = FONT_GRANDE if grande else FONT_PEQUENA
    ancho_texto, _ = fuente.size(texto)
    escribir_texto((ancho_pantalla - ancho_texto) / 2, y, texto, color, grande)

def dibujar_cubo_simple(tamano=1.0):
    if cubo_optimizado:
        cubo_optimizado.dibujar(tamano)

def dibujar_cubo_texturizado(x, y, z, ancho, alto, largo, tex_id=None, reps_x=1.0, reps_y=1.0):
    glPushMatrix()
    glTranslatef(x, y + alto / 2, z)
    glScalef(ancho, alto, largo)
    
    if tex_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glColor3f(1, 1, 1)
    else:
        glDisable(GL_TEXTURE_2D)
        
    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, 0)
    glVertex3f(-0.5, -0.5, 0.5)
    glTexCoord2f(reps_x, 0)
    glVertex3f(0.5, -0.5, 0.5)
    glTexCoord2f(reps_x, reps_y)
    glVertex3f(0.5, 0.5, 0.5)
    glTexCoord2f(0, reps_y)
    glVertex3f(-0.5, 0.5, 0.5)
    
    glNormal3f(0, 0, -1)
    glTexCoord2f(reps_x, 0)
    glVertex3f(-0.5, -0.5, -0.5)
    glTexCoord2f(reps_x, reps_y)
    glVertex3f(-0.5, 0.5, -0.5)
    glTexCoord2f(0, reps_y)
    glVertex3f(0.5, 0.5, -0.5)
    glTexCoord2f(0, 0)
    glVertex3f(0.5, -0.5, -0.5)
    
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0, 0)
    glVertex3f(-0.5, -0.5, -0.5)
    glTexCoord2f(reps_x, 0)
    glVertex3f(-0.5, -0.5, 0.5)
    glTexCoord2f(reps_x, reps_y)
    glVertex3f(-0.5, 0.5, 0.5)
    glTexCoord2f(0, reps_y)
    glVertex3f(-0.5, 0.5, -0.5)
    
    glNormal3f(1, 0, 0)
    glTexCoord2f(reps_x, 0)
    glVertex3f(0.5, -0.5, -0.5)
    glTexCoord2f(reps_x, reps_y)
    glVertex3f(0.5, 0.5, -0.5)
    glTexCoord2f(0, reps_y)
    glVertex3f(0.5, 0.5, 0.5)
    glTexCoord2f(0, 0)
    glVertex3f(0.5, -0.5, 0.5)
    glEnd()
    
    glDisable(GL_TEXTURE_2D)
    glColor3f(0.2, 0.2, 0.2)
    
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glVertex3f(-0.5, 0.5, -0.5)
    glVertex3f(-0.5, 0.5, 0.5)
    glVertex3f(0.5, 0.5, 0.5)
    glVertex3f(0.5, 0.5, -0.5)
    
    glNormal3f(0, -1, 0)
    glVertex3f(-0.5, -0.5, -0.5)
    glVertex3f(0.5, -0.5, -0.5)
    glVertex3f(0.5, -0.5, 0.5)
    glVertex3f(-0.5, -0.5, 0.5)
    glEnd()
    
    glPopMatrix()

def dibujar_piso_texturizado():
    tex_id = texturas.get('suelo')
    if tex_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glColor3f(0.8, 0.8, 0.8)
    else:
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.1, 0.1, 0.12)
        
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    lim = 380.0
    rep = 30.0
    
    glTexCoord2f(0, 0)
    glVertex3f(-lim, 0, lim)
    glTexCoord2f(rep, 0)
    glVertex3f(lim, 0, lim)
    glTexCoord2f(rep, rep)
    glVertex3f(lim, 0, -lim)
    glTexCoord2f(0, rep)
    glVertex3f(-lim, 0, -lim)
    glEnd()
    glDisable(GL_TEXTURE_2D)

def dibujar_pistas(cols, filas, tc, x_offset, z_inicio, pistas_x, pistas_z, dir_h, dir_v):
    tex_pista = texturas.get('pista')
    if not tex_pista:
        return

    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_pista)
    glColor3f(1.0, 1.0, 1.0)

    glEnable(GL_POLYGON_OFFSET_FILL)
    glPolygonOffset(-1.0, -1.0)
    
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)

    escala = 20.0
    x_f = x_offset + (cols * tc)
    
    for j in pistas_x:
        z_cen = z_inicio - (j * tc)
        z1 = z_cen + tc / 2
        z2 = z_cen - tc / 2
        
        glTexCoord2f(x_offset / escala, z1 / escala)
        glVertex3f(x_offset, 0.0, z1)
        glTexCoord2f(x_f / escala, z1 / escala)
        glVertex3f(x_f, 0.0, z1)
        glTexCoord2f(x_f / escala, z2 / escala)
        glVertex3f(x_f, 0.0, z2)
        glTexCoord2f(x_offset / escala, z2 / escala)
        glVertex3f(x_offset, 0.0, z2)

    z_f = z_inicio - (filas * tc)
    for i in pistas_z:
        x_cen = x_offset + (i * tc)
        x1 = x_cen - tc / 2
        x2 = x_cen + tc / 2
        
        glTexCoord2f(x1 / escala, z_inicio / escala)
        glVertex3f(x1, 0.0, z_inicio)
        glTexCoord2f(x2 / escala, z_inicio / escala)
        glVertex3f(x2, 0.0, z_inicio)
        glTexCoord2f(x2 / escala, z_f / escala)
        glVertex3f(x2, 0.0, z_f)
        glTexCoord2f(x1 / escala, z_f / escala)
        glVertex3f(x1, 0.0, z_f)
        
    glEnd()
    
    glDisable(GL_POLYGON_OFFSET_FILL)
    glDisable(GL_TEXTURE_2D)

def dibujar_skybox(cam_pos):
    tex = texturas.get('cielo')
    if not tex:
        return
        
    glPushMatrix()
    glLoadIdentity()

    glDisable(GL_FOG)
    glDepthMask(GL_FALSE)
    glDisable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex)
    glColor3f(1.0, 1.0, 1.0)
    
    glTranslatef(cam_pos[0], cam_pos[1], cam_pos[2])
    s = 2000.0
    
    glBegin(GL_QUADS)
    
    glTexCoord2f(0, 0); glVertex3f(-s, -s, -s)
    glTexCoord2f(1, 0); glVertex3f(s, -s, -s)
    glTexCoord2f(1, 1); glVertex3f(s, s, -s)
    glTexCoord2f(0, 1); glVertex3f(-s, s, -s)
    
    glTexCoord2f(0, 0); glVertex3f(s, -s, s)
    glTexCoord2f(1, 0); glVertex3f(-s, -s, s)
    glTexCoord2f(1, 1); glVertex3f(-s, s, s)
    glTexCoord2f(0, 1); glVertex3f(s, s, s)
    
    glTexCoord2f(0, 0); glVertex3f(-s, -s, s)
    glTexCoord2f(1, 0); glVertex3f(-s, -s, -s)
    glTexCoord2f(1, 1); glVertex3f(-s, s, -s)
    glTexCoord2f(0, 1); glVertex3f(-s, s, s)
    
    glTexCoord2f(0, 0); glVertex3f(s, -s, -s)
    glTexCoord2f(1, 0); glVertex3f(s, -s, s)
    glTexCoord2f(1, 1); glVertex3f(s, s, s)
    glTexCoord2f(0, 1); glVertex3f(s, s, -s)
    
    glTexCoord2f(0, 0); glVertex3f(-s, s, -s)
    glTexCoord2f(1, 0); glVertex3f(s, s, -s)
    glTexCoord2f(1, 1); glVertex3f(s, s, s)
    glTexCoord2f(0, 1); glVertex3f(-s, s, s)
    
    glTexCoord2f(0, 0); glVertex3f(-s, -s, s)
    glTexCoord2f(1, 0); glVertex3f(s, -s, s)
    glTexCoord2f(1, 1); glVertex3f(s, -s, -s)
    glTexCoord2f(0, 1); glVertex3f(-s, -s, -s)
    
    glEnd()
    
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_LIGHTING)
    glDepthMask(GL_TRUE)
    glEnable(GL_FOG)
    glPopMatrix()

def dibujar_sombra(x, y, z, escala, opacidad):
    glDisable(GL_LIGHTING)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDepthMask(GL_FALSE)
    
    glPushMatrix()
    glTranslatef(x, y + 0.05, z)
    glScalef(escala, 1, escala)
    glRotatef(90, 1, 0, 0)
    glColor4f(0.0, 0.0, 0.0, opacidad)
    
    glBegin(GL_POLYGON)
    for i in range(16):
        theta = 2.0 * math.pi * i / 16.0
        glVertex2f(0.6 * math.cos(theta), 0.6 * math.sin(theta))
    glEnd()
    
    glPopMatrix()
    glDepthMask(GL_TRUE)
    glDisable(GL_BLEND)
    glEnable(GL_LIGHTING)

def aplicar_clima(clima):
    if clima == 'noche':
        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_LINEAR)
        glFogf(GL_FOG_START, 30.0)
        glFogf(GL_FOG_END, 350.0)
        glFogfv(GL_FOG_COLOR, [0.15, 0.2, 0.3, 1.0])
        glClearColor(0.15, 0.2, 0.3, 1)
        glLightfv(GL_LIGHT0, GL_POSITION, [20.0, 40.0, 20.0, 0.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.05, 0.05, 0.15, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.2, 0.2, 0.3, 1.0])
        texturas['cielo'] = texturas.get('cielo_noche')
    elif clima == 'dia':
        glDisable(GL_FOG)
        glClearColor(0.5, 0.7, 1.0, 1)
        glLightfv(GL_LIGHT0, GL_POSITION, [10.0, 80.0, 10.0, 0.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.5, 0.5, 0.55, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 0.95, 0.9, 1.0])
        texturas['cielo'] = texturas.get('cielo_dia')
    elif clima == 'tarde':
        glDisable(GL_FOG)
        glClearColor(0.8, 0.4, 0.2, 1)
        glLightfv(GL_LIGHT0, GL_POSITION, [-60.0, 15.0, -60.0, 0.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.4, 0.25, 0.15, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 0.55, 0.25, 1.0])
        texturas['cielo'] = texturas.get('cielo_tarde')

def dibujar_radar(dron, grid, mcols, mfilas, mtc, mxo, mzi, npcs, puntos):
    ancho = 250
    alto = 250
    x_base = 20
    y_base = 20
    
    glDisable(GL_TEXTURE_2D)
    glDisable(GL_LIGHTING)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    glColor4f(0, 0.1, 0.0, 0.8)
    glRectf(x_base, y_base, x_base + ancho, y_base + alto)
    
    glLineWidth(2)
    glColor3f(0, 1, 0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x_base, y_base)
    glVertex2f(x_base + ancho, y_base)
    glVertex2f(x_base + ancho, y_base + alto)
    glVertex2f(x_base, y_base + alto)
    glEnd()
    
    cx = x_base + ancho / 2
    cz = y_base + alto / 2
    escala = ancho / (mcols * mtc)
    
    glBegin(GL_QUADS)
    for i in range(mcols):
        for j in range(mfilas):
            tipo = grid[j][i]
            if tipo == 'E':
                glColor3f(0.4, 0.4, 0.4)
            elif tipo == 'P':
                glColor3f(0.2, 0.2, 0.2)
            elif tipo in ['C_MAIN', 'C_SUB', 'C']:
                glColor3f(0.0, 0.0, 0.8)
            else:
                continue
                
            wx = mxo + (i * mtc)
            wz = mzi - (j * mtc)
            dx = (wx - dron.posicion[0]) * escala
            dz = (wz - dron.posicion[2]) * escala
            
            if abs(dx) < ancho / 2 and abs(dz) < alto / 2:
                s = (mtc * escala) / 2
                glVertex2f(cx + dx - s, cz + dz - s)
                glVertex2f(cx + dx + s, cz + dz - s)
                glVertex2f(cx + dx + s, cz + dz + s)
                glVertex2f(cx + dx - s, cz + dz + s)
    glEnd()
    
    textos_radar = []
    glBegin(GL_QUADS)
    for p in puntos:
        dx = (p.pos[0] - dron.posicion[0]) * escala
        dz = (p.pos[2] - dron.posicion[2]) * escala
        
        if abs(dx) < ancho / 2 and abs(dz) < alto / 2:
            if p.recolectado:
                hubo_arresto = any(arr['sector'] == p.orden for arr in dron.registro_arrestos)
                if hubo_arresto:
                    glColor3f(0.0, 0.4, 1.0)
                else:
                    glColor3f(0.0, 0.8, 0.0)
            else:
                glColor3f(0.8, 0.8, 0.0)
                
            s = (mtc * escala) / 1.5
            glVertex2f(cx + dx - s, cz + dz - s)
            glVertex2f(cx + dx + s, cz + dz - s)
            glVertex2f(cx + dx + s, cz + dz + s)
            glVertex2f(cx + dx - s, cz + dz + s)
            
            offset_x = 4 if p.orden < 10 else 8
            textos_radar.append((cx + dx - offset_x, cz + dz - 8, str(p.orden)))
    glEnd()
    
    glPointSize(5)
    glBegin(GL_POINTS)
    for n in npcs:
        if n.tipo == 'policia' and n.estado_policia != 'base':
            glColor3f(0.0, 0.5, 1.0)
            dx = (n.pos[0] - dron.posicion[0]) * escala
            dz = (n.pos[2] - dron.posicion[2]) * escala
            if abs(dx) < ancho / 2 and abs(dz) < alto / 2:
                glVertex2f(cx + dx, cz + dz)
    glEnd()

    glPushMatrix()
    glTranslatef(cx, cz, 0)
    glRotatef(-dron.rotacion, 0, 0, 1)
    glColor3f(1.0, 0.0, 0.0)
    glBegin(GL_TRIANGLES)
    glVertex2f(0, -6)
    glVertex2f(-4, 4)
    glVertex2f(4, 4)
    glEnd()
    glPopMatrix()
    
    for tx, ty, txt in textos_radar:
        escribir_texto(tx, ty, txt, (0, 0, 0))
        
    escribir_texto(x_base + 5, y_base + alto + 5, "RADAR TÁCTICO", (0, 1, 0))
    escribir_texto(x_base + ancho - 80, y_base + alto + 5, f"X:{dron.posicion[0]:.0f} Z:{dron.posicion[2]:.0f}", (0, 1, 0))
    
    glEnable(GL_LIGHTING)
    glEnable(GL_TEXTURE_2D)
    glDisable(GL_BLEND)

def dibujar_hud_patrullaje(dron, total_objetivos, grid, mcols, mfilas, mtc, mxo, mzi, npcs, puntos):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, ANCHO_VENTANA, 0, ALTO_VENTANA)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    
    centro_y = ALTO_VENTANA / 2
    glColor3f(1, 1, 1)
    escribir_texto(20, ALTO_VENTANA - 30, f"ALTITUD: {dron.posicion[1]:.1f}m")
    escribir_texto(20, ALTO_VENTANA - 50, f"SECTORES VERIFICADOS: {dron.sectores_verificados}/{total_objetivos}")
    
    bat_porc = int((dron.bateria / BATERIA_DRON) * 100)
    escribir_texto(20, ALTO_VENTANA - 80, f"BATERIA: {bat_porc}%")
    glColor3f(0.2, 0.2, 0.2)
    glRectf(130, ALTO_VENTANA - 85, 330, ALTO_VENTANA - 70)
    
    if bat_porc > 50:
        col_bat = (0, 1, 0)
    elif bat_porc > 20:
        col_bat = (1, 1, 0)
    else:
        col_bat = (1, 0, 0)
        
    glColor3fv(col_bat)
    glRectf(130, ALTO_VENTANA - 85, 130 + (bat_porc * 2), ALTO_VENTANA - 70)
    
    if dron.tipo_alerta:
        if dron.tipo_alerta == "Central":
            escribir_texto_centrado(centro_y + 50, dron.mensaje_hud, (0.0, 0.8, 0.4), grande=True)
        else:
            t1 = "Aviso: "
            t2 = dron.tipo_alerta
            t3 = f" a {dron.dist_alerta:.1f} metros."
            
            c2 = (1, 0, 0) if dron.tipo_alerta in ["Pared", "Techo"] else (0, 0, 0)
            
            w1, _ = FONT_GRANDE.size(t1)
            w2, _ = FONT_GRANDE.size(t2)
            w3, _ = FONT_GRANDE.size(t3)
            start_x = (ANCHO_VENTANA - (w1 + w2 + w3)) / 2
            
            escribir_texto(start_x, centro_y + 50, t1, (1, 1, 0), grande=True)
            escribir_texto(start_x + w1, centro_y + 50, t2, c2, grande=True)
            escribir_texto(start_x + w1 + w2, centro_y + 50, t3, (1, 1, 0), grande=True)
            
    elif dron.alerta_activa:
        escribir_texto_centrado(centro_y + 50, "¡Sujeto Sospechoso Detectado! Presiona [E] para Intervenir", (1, 0, 0), grande=True)
    elif dron.tiempo_mensaje > 0 and dron.mensaje_hud:
        escribir_texto_centrado(centro_y + 50, dron.mensaje_hud, (1, 1, 0), grande=True)
        
    pos_x_registro = ANCHO_VENTANA - 350
    escribir_texto(pos_x_registro, ALTO_VENTANA - 30, "TELEMETRÍA EN VIVO:", (0.5, 0.8, 1))
    escribir_texto(pos_x_registro, ALTO_VENTANA - 60, f"Progreso de Ruta: {dron.sectores_verificados}/{total_objetivos}", (1, 1, 1))
    escribir_texto(pos_x_registro, ALTO_VENTANA - 85, f"Arrestos Confirmados: {dron.ladrones_arrestados}/{dron.ladrones_totales}", (1, 1, 1))
    escribir_texto(pos_x_registro, ALTO_VENTANA - 110, f"Población Visualizada: {dron.npcs_totales}", (1, 1, 1))
    
    dibujar_radar(dron, grid, mcols, mfilas, mtc, mxo, mzi, npcs, puntos)
    
    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def dibujar_rectangulo(x, y, ancho, alto, color):
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + ancho, y)
    glVertex2f(x + ancho, y + alto)
    glVertex2f(x, y + alto)
    glEnd()
    glDisable(GL_BLEND)

def dibujar_menu_principal(mx, my, mostrar_manual):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, ANCHO_VENTANA, 0, ALTO_VENTANA)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)

    dibujar_rectangulo(0, 0, ANCHO_VENTANA, ALTO_VENTANA, COLOR_MUNI_FONDO)
    
    centro_y = ALTO_VENTANA / 2
    escribir_texto_centrado(centro_y + 180, "CENTRO DE MONITOREO MUNICIPAL", (0.8, 0.7, 0.2), grande=True)
    escribir_texto_centrado(centro_y + 130, "SISTEMA INTEGRADO DE SEGURIDAD CIUDADANA", (1, 1, 1), grande=True)
    escribir_texto_centrado(centro_y + 90, "Proyecto Final - Computación Gráfica y Visual", (0.6, 0.8, 1))

    if mostrar_manual:
        dibujar_rectangulo(BOTON_X - 100, BOTON_Y_3 - 40, BOTON_ANCHO + 200, 290, (0.0, 0.0, 0.0, 0.8))
        escribir_texto_centrado(centro_y, "MANUAL DE OPERACIONES TÁCTICAS", (0.8, 0.7, 0.2))
        escribir_texto_centrado(centro_y - 30, "[W / S] Propulsión Frontal / Trasera", (1, 1, 1))
        escribir_texto_centrado(centro_y - 55, "[A / D] Desplazamiento Lateral", (1, 1, 1))
        escribir_texto_centrado(centro_y - 80, "[ESPACIO / SHIFT] Ascenso / Descenso Vertical", (1, 1, 1))
        escribir_texto_centrado(centro_y - 105, "[V] Alternar Cámara (1ra/3ra Persona)", (1, 1, 1))
        escribir_texto_centrado(centro_y - 130, "[T] Alternar Clima Ambiental", (1, 1, 1))
        escribir_texto_centrado(centro_y - 155, "[E] Desplegar Unidad de Intervención", (1, 0.3, 0.3))
        
        col_btn = COLOR_MUNI_HOVER if (BOTON_X <= mx <= BOTON_X + BOTON_ANCHO and BOTON_Y_4 <= my <= BOTON_Y_4 + BOTON_ALTO) else COLOR_MUNI_BOTON
        dibujar_rectangulo(BOTON_X, BOTON_Y_4, BOTON_ANCHO, BOTON_ALTO, col_btn)
        escribir_texto_centrado(BOTON_Y_4 + 15, "[ VOLVER AL MENÚ ]", COLOR_MUNI_TEXTO)
    else:
        col_btn1 = COLOR_MUNI_HOVER if (BOTON_X <= mx <= BOTON_X + BOTON_ANCHO and BOTON_Y_1 <= my <= BOTON_Y_1 + BOTON_ALTO) else COLOR_MUNI_BOTON
        dibujar_rectangulo(BOTON_X, BOTON_Y_1, BOTON_ANCHO, BOTON_ALTO, col_btn1)
        escribir_texto_centrado(BOTON_Y_1 + 15, "[ INICIAR PATRULLAJE DE RUTINA ]", COLOR_MUNI_TEXTO)

        col_btn2 = COLOR_MUNI_HOVER if (BOTON_X <= mx <= BOTON_X + BOTON_ANCHO and BOTON_Y_2 <= my <= BOTON_Y_2 + BOTON_ALTO) else COLOR_MUNI_BOTON
        dibujar_rectangulo(BOTON_X, BOTON_Y_2, BOTON_ANCHO, BOTON_ALTO, col_btn2)
        escribir_texto_centrado(BOTON_Y_2 + 15, "[ HISTORIAL DE OPERACIONES ]", COLOR_MUNI_TEXTO)

        col_btn3 = COLOR_MUNI_HOVER if (BOTON_X <= mx <= BOTON_X + BOTON_ANCHO and BOTON_Y_3 <= my <= BOTON_Y_3 + BOTON_ALTO) else COLOR_MUNI_BOTON
        dibujar_rectangulo(BOTON_X, BOTON_Y_3, BOTON_ANCHO, BOTON_ALTO, col_btn3)
        escribir_texto_centrado(BOTON_Y_3 + 15, "[ MANUAL DE OPERACIONES ]", COLOR_MUNI_TEXTO)

        col_btn4 = COLOR_MUNI_HOVER if (BOTON_X <= mx <= BOTON_X + BOTON_ANCHO and BOTON_Y_4 <= my <= BOTON_Y_4 + BOTON_ALTO) else COLOR_MUNI_BOTON
        dibujar_rectangulo(BOTON_X, BOTON_Y_4, BOTON_ANCHO, BOTON_ALTO, col_btn4)
        escribir_texto_centrado(BOTON_Y_4 + 15, "[ DESCONECTAR SISTEMA ]", COLOR_MUNI_TEXTO)

    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def dibujar_historial_misiones(ops, mx, my):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, ANCHO_VENTANA, 0, ALTO_VENTANA)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)

    dibujar_rectangulo(0, 0, ANCHO_VENTANA, ALTO_VENTANA, COLOR_MUNI_FONDO)
    escribir_texto_centrado(ALTO_VENTANA - 100, "HISTORIAL DE OPERACIONES TÁCTICAS", (0.8, 0.7, 0.2), grande=True)

    y_offset = ALTO_VENTANA - 180
    if not ops:
        escribir_texto_centrado(y_offset, "No hay registros de operaciones en esta sesión.", COLOR_MUNI_TEXTO)
    else:
        escribir_texto_centrado(y_offset, "RESULTADO        |        TIEMPO DE VUELO", (0.5, 0.8, 1))
        y_offset -= 40
        for i, op in enumerate(reversed(ops[-10:])):
            color_res = COLOR_MUNI_EXITO if op['exito'] else COLOR_MUNI_ALERTA
            texto_res = "ÉXITO" if op['exito'] else "FALLO"
            escribir_texto_centrado(y_offset, f"MISIÓN {len(ops)-i}: {texto_res}        |        {op['t']:.1f} seg", color_res)
            y_offset -= 30

    col_btn = COLOR_MUNI_HOVER if (BOTON_X <= mx <= BOTON_X + BOTON_ANCHO and BOTON_Y_4 <= my <= BOTON_Y_4 + BOTON_ALTO) else COLOR_MUNI_BOTON
    dibujar_rectangulo(BOTON_X, BOTON_Y_4, BOTON_ANCHO, BOTON_ALTO, col_btn)
    escribir_texto_centrado(BOTON_Y_4 + 15, "[ VOLVER AL MENÚ ]", COLOR_MUNI_TEXTO)

    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def dibujar_pantalla_reporte(dron, total_objetivos, mx, my):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, ANCHO_VENTANA, 0, ALTO_VENTANA)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    
    dibujar_rectangulo(0, 0, ANCHO_VENTANA, ALTO_VENTANA, (0.0, 0.0, 0.0, 0.85))
    centro_y = ALTO_VENTANA / 2

    if dron.estado == "MISION_COMPLETA":
        escribir_texto_centrado(centro_y + 100, "REPORTE TÁCTICO: MISIÓN COMPLETADA", COLOR_MUNI_EXITO, grande=True)
        escribir_texto_centrado(centro_y + 40, f"Sectores Patrullados: {dron.sectores_verificados}/{total_objetivos}", COLOR_MUNI_TEXTO)
        escribir_texto_centrado(centro_y + 10, f"Población Evaluada: {dron.npcs_totales} civiles", COLOR_MUNI_TEXTO)
        escribir_texto_centrado(centro_y - 20, f"Intervenciones Exitosas: {dron.ladrones_arrestados} de {dron.ladrones_totales} sospechosos", COLOR_MUNI_TEXTO)
        escribir_texto_centrado(centro_y - 50, f"Tiempo Total de Vuelo: {dron.tiempo_final:.1f} segundos", COLOR_MUNI_TEXTO)
        escribir_texto_centrado(centro_y - 100, "El documento PDF ha sido generado y enviado a la Central.", (0.5, 0.8, 1))
    else:
        if dron.estado == "BATERIA_AGOTADA":
            msj = f"PÉRDIDA DE COMUNICACIÓN: Batería Agotada (X:{dron.posicion[0]:.1f}, Z:{dron.posicion[2]:.1f})"
        elif dron.estado == "ROBADO":
            msj = f"UNIDAD COMPROMETIDA: Dron Interceptado (X:{dron.posicion[0]:.1f}, Z:{dron.posicion[2]:.1f})"
        else:
            msj = f"DAÑO CRÍTICO: Dron Accidentado (X:{dron.posicion[0]:.1f}, Z:{dron.posicion[2]:.1f})"
            
        escribir_texto_centrado(centro_y + 60, "REPORTE TÁCTICO: MISIÓN FALLIDA", COLOR_MUNI_ALERTA, grande=True)
        escribir_texto_centrado(centro_y + 10, msj, COLOR_MUNI_TEXTO)
        escribir_texto_centrado(centro_y - 40, "Se ha emitido una alerta prioritaria a la Central.", (0.8, 0.7, 0.2))

    col_btn3 = COLOR_MUNI_HOVER if (BOTON_X <= mx <= BOTON_X + BOTON_ANCHO and BOTON_Y_3 <= my <= BOTON_Y_3 + BOTON_ALTO) else COLOR_MUNI_BOTON
    dibujar_rectangulo(BOTON_X, BOTON_Y_3, BOTON_ANCHO, BOTON_ALTO, col_btn3)
    escribir_texto_centrado(BOTON_Y_3 + 15, "[ VOLVER AL CENTRO DE MANDO ]", COLOR_MUNI_TEXTO)
    
    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)