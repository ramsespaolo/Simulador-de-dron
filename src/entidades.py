import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import random
import math

import graficos
from constantes import ACELERACION, GRAVEDAD, VELOCIDAD_MAXIMA, FRICCION_AIRE, BATERIA_DRON

class Semaforo:
    def __init__(self, x, z, axis, dir):
        self.pos = np.array([x, 0, z], dtype=float)
        self.axis = axis
        self.dir = dir
        self.estado = 'VERDE'
        self.linea_paro = x if axis == 0 else z
        
    def actualizar(self):
        t = (pygame.time.get_ticks() // 1000) % 40
        if self.axis == 0:
            if t < 18:
                self.estado = 'VERDE'
            elif t < 20:
                self.estado = 'AMARILLO'
            else:
                self.estado = 'ROJO'
        else:
            if t < 20:
                self.estado = 'ROJO'
            elif t < 38:
                self.estado = 'VERDE'
            else:
                self.estado = 'AMARILLO'
            
    def dibujar_poste(self):
        glPushMatrix()
        glTranslatef(self.pos[0], 0, self.pos[2])
        if self.axis == 0:
            glRotatef(90 if self.dir == 1 else -90, 0, 1, 0)
        else:
            glRotatef(0 if self.dir == 1 else 180, 0, 1, 0)
            
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.2, 0.2, 0.2)
        
        glPushMatrix()
        glRotatef(-90, 1, 0, 0)
        gluCylinder(graficos.quadric_comun, 0.1, 0.1, 4.0, 6, 1)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0, 3.5, -0.2)
        glScalef(0.4, 1.2, 0.3)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        glEnable(GL_TEXTURE_2D)
        glPopMatrix()
        
    def dibujar_luces(self):
        glPushMatrix()
        glTranslatef(self.pos[0], 0, self.pos[2])
        if self.axis == 0:
            glRotatef(90 if self.dir == 1 else -90, 0, 1, 0)
        else:
            glRotatef(0 if self.dir == 1 else 180, 0, 1, 0)
            
        glDisable(GL_TEXTURE_2D)
        glTranslatef(0, 3.0, -0.35)
        cols = {'ROJO': (1, 0, 0), 'AMARILLO': (1, 1, 0), 'VERDE': (0, 1, 0)}
        offs = {'ROJO': 0.8, 'AMARILLO': 0.4, 'VERDE': 0.0}
        
        for est, col in cols.items():
            glPushMatrix()
            glTranslatef(0, offs[est], 0)
            if self.estado == est:
                glColor3fv(col)
                glMaterialfv(GL_FRONT, GL_EMISSION, [*col, 1])
            else:
                glColor3f(col[0] * 0.2, col[1] * 0.2, col[2] * 0.2)
                glMaterialfv(GL_FRONT, GL_EMISSION, [0, 0, 0, 1])
            gluSphere(graficos.quadric_comun, 0.15, 8, 8)
            glMaterialfv(GL_FRONT, GL_EMISSION, [0, 0, 0, 1])
            glPopMatrix()
            
        glEnable(GL_TEXTURE_2D)
        glPopMatrix()

class Farola:
    def __init__(self, x, z):
        self.x = x
        self.z = z

    def dibujar(self):
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.2, 0.2, 0.2)
        
        glPushMatrix()
        glRotatef(-90, 1, 0, 0)
        gluCylinder(graficos.quadric_comun, 0.1, 0.1, 4.0, 6, 1)
        glPopMatrix()
        
        glTranslatef(0, 4.0, 0)
        glColor3f(1, 1, 0)
        glMaterialfv(GL_FRONT, GL_EMISSION, [1, 1, 0, 1])
        gluSphere(graficos.quadric_comun, 0.3, 8, 8)
        glMaterialfv(GL_FRONT, GL_EMISSION, [0, 0, 0, 1])
        
        glEnable(GL_TEXTURE_2D)
        glPopMatrix()

class Arbol:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.altura = random.uniform(3.0, 5.0)

    def dibujar(self):
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.4, 0.26, 0.13)
        
        glPushMatrix()
        glRotatef(-90, 1, 0, 0)
        gluCylinder(graficos.quadric_comun, 0.2, 0.2, 1.5, 8, 8)
        glPopMatrix()
        
        glColor3f(0.1, 0.5, 0.1)
        glTranslatef(0, 1.5, 0)
        glRotatef(-90, 1, 0, 0)
        gluCylinder(graficos.quadric_comun, 1.2, 0.0, self.altura, 8, 5)
        glEnable(GL_TEXTURE_2D)
        glPopMatrix()

class SenalTransito:
    def __init__(self, x, z, tex_nombre):
        self.x = x
        self.z = z
        self.tex_id = graficos.texturas.get(tex_nombre)
        self.altura_poste = 4.0

    def dibujar(self):
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.5, 0.5, 0.5)
        
        glPushMatrix()
        glTranslatef(0, self.altura_poste / 2, 0)
        glScalef(0.15, self.altura_poste, 0.15)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        if self.tex_id:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.tex_id)
            glColor3f(1, 1, 1)
            glPushMatrix()
            glTranslatef(0, self.altura_poste, 0.1)
            glBegin(GL_QUADS)
            glTexCoord2f(0, 0)
            glVertex3f(-0.6, -0.6, 0)
            glTexCoord2f(1, 0)
            glVertex3f(0.6, -0.6, 0)
            glTexCoord2f(1, 1)
            glVertex3f(0.6, 0.6, 0)
            glTexCoord2f(0, 1)
            glVertex3f(-0.6, 0.6, 0)
            glEnd()
            glPopMatrix()
            
        glDisable(GL_TEXTURE_2D)
        glPopMatrix()

class Civil:
    def __init__(self, px, pz, tc, tipo='normal'):
        self.min_x = px - tc / 2.2
        self.max_x = px + tc / 2.2
        self.min_z = pz - tc / 2.2
        self.max_z = pz + tc / 2.2
        self.pos = np.array([random.uniform(self.min_x, self.max_x), 0.0, random.uniform(self.min_z, self.max_z)], dtype=float)
        self.velocidad = np.array([random.uniform(-0.02, 0.02), 0, random.uniform(-0.02, 0.02)])
        self.tipo = tipo
        self.capturado = False
        self.detectado = False
        self.estado_policia = 'none'
        
        if self.tipo == 'ladron':
            self.color_camisa = (0.05, 0.05, 0.05)
            self.color_pantalon = (0.02, 0.02, 0.02)
        elif self.tipo == 'policia':
            self.color_camisa = (0.1, 0.2, 0.8)
            self.color_pantalon = (0.0, 0.1, 0.3)
        else:
            self.color_camisa = (random.uniform(0.3, 1.0), random.uniform(0.3, 1.0), random.uniform(0.3, 1.0))
            self.color_pantalon = (random.uniform(0.2, 0.8), random.uniform(0.2, 0.8), random.uniform(0.2, 0.8))
            
        self.color_piel = (0.9, 0.7, 0.6)
        self.altura_scale = random.uniform(0.9, 1.15)
        self.ancho_scale = random.uniform(0.9, 1.1)
        self.t = pygame.time.get_ticks()
        self.fase = random.uniform(0, 100)
        self.perseguir = False

    def actualizar(self, pd, alerta):
        if self.tipo == 'policia':
            if self.estado_policia == 'base':
                self.velocidad = np.array([0.0, 0.0, 0.0])
            self.pos += self.velocidad
            return
            
        if self.capturado:
            return
            
        self.detectado = (self.tipo == 'ladron' and alerta)
        
        if self.detectado:
            self.perseguir = True
            d = (pd - self.pos)
            d[1] = 0
            if np.linalg.norm(d) > 0:
                self.velocidad = (d / np.linalg.norm(d)) * 0.08
        else:
            self.perseguir = False
            if pygame.time.get_ticks() - self.t > 3000:
                self.velocidad = np.array([random.uniform(-0.02, 0.02), 0, random.uniform(-0.02, 0.02)])
                self.t = pygame.time.get_ticks()
                
        self.pos += self.velocidad
        
        if self.pos[0] < self.min_x or self.pos[0] > self.max_x:
            self.velocidad[0] *= -1
            self.pos[0] = np.clip(self.pos[0], self.min_x, self.max_x)
            
        if self.pos[2] < self.min_z or self.pos[2] > self.max_z:
            self.velocidad[2] *= -1
            self.pos[2] = np.clip(self.pos[2], self.min_z, self.max_z)

    def dibujar_parte(self, dx, dy, dz, sx, sy, sz, color, rot_angle=0, mat_emit=None):
        glPushMatrix()
        glTranslatef(dx, dy, dz)
        if rot_angle != 0:
            glRotatef(rot_angle, 1, 0, 0)
        glScalef(sx * self.ancho_scale, sy * self.altura_scale, sz * self.ancho_scale)
        glColor3fv(color)
        if mat_emit:
            glMaterialfv(GL_FRONT, GL_EMISSION, mat_emit)
        graficos.dibujar_cubo_simple(1)
        if mat_emit:
            glMaterialfv(GL_FRONT, GL_EMISSION, [0, 0, 0, 1])
        glPopMatrix()

    def dibujar(self):
        if self.tipo == 'policia' and self.estado_policia == 'base':
            return
            
        glPushMatrix()
        glTranslatef(self.pos[0], 0, self.pos[2])
        if np.linalg.norm(self.velocidad) > 0:
            glRotatef(math.degrees(math.atan2(self.velocidad[0], self.velocidad[2])), 0, 1, 0)
            
        glDisable(GL_TEXTURE_2D)
        t = (pygame.time.get_ticks() * (0.012 if self.perseguir else 0.007)) + self.fase
        sl = math.sin(t) * 30.0
        sa = math.sin(t + math.pi) * 30.0
        h = 1.3 * self.altura_scale
        w = 0.45 * self.ancho_scale
        
        glPushMatrix()
        glTranslatef(-0.12 * self.ancho_scale, h / 2, 0)
        glRotatef(sl, 1, 0, 0)
        glTranslatef(0, -h / 4, 0)
        self.dibujar_parte(0, 0, 0, 0.18, 0.85, 0.2, self.color_pantalon)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef(0.12 * self.ancho_scale, h / 2, 0)
        glRotatef(-sl, 1, 0, 0)
        glTranslatef(0, -h / 4, 0)
        self.dibujar_parte(0, 0, 0, 0.18, 0.85, 0.2, self.color_pantalon)
        glPopMatrix()
        
        self.dibujar_parte(0, 1.15, 0, w, 0.65, 0.25, self.color_camisa)
        self.dibujar_parte(0, 1.55, 0, 0.1, 0.1, 0.1, self.color_piel)
        
        col_cabeza = self.color_piel
        emi_cabeza = None
        if self.detectado and (pygame.time.get_ticks() % 500) < 250:
            col_cabeza = (1, 0, 0)
            emi_cabeza = [1, 0, 0, 1]
            
        self.dibujar_parte(0, 1.75, 0, 0.28, 0.3, 0.28, col_cabeza, 0, emi_cabeza)
        hh = 1.4 * self.altura_scale
        
        glPushMatrix()
        glTranslatef(-(w / 2 + 0.05), hh, 0)
        glRotatef(sa, 1, 0, 0)
        glTranslatef(0, -0.3, 0)
        self.dibujar_parte(0, 0, 0, 0.12, 0.65, 0.12, self.color_camisa)
        glPopMatrix()
        
        glPushMatrix()
        glTranslatef((w / 2 + 0.05), hh, 0)
        glRotatef(-sa, 1, 0, 0)
        glTranslatef(0, -0.3, 0)
        self.dibujar_parte(0, 0, 0, 0.12, 0.65, 0.12, self.color_camisa)
        glPopMatrix()
        
        glEnable(GL_TEXTURE_2D)
        glPopMatrix()

class Coche:
    def __init__(self, x, z, axis, direccion=1, limit_x=800, limit_z=800):
        self.pos = np.array([x, 0.2, z], dtype=float)
        self.axis = axis
        self.dir = direccion
        self.velocidad_base = random.uniform(0.3, 0.7) * direccion
        self.speed = self.velocidad_base
        self.color = (random.random(), random.random(), random.random())
        self.girando = False
        self.lim_x = limit_x
        self.lim_z = limit_z
        self.in_intersection = False
        
    def actualizar(self, semaforos_ref, coches_ref, intersecciones):
        frenar = False
        idx = 0 if self.axis == 0 else 2
        
        for c in coches_ref:
            if c != self and c.axis == self.axis and c.dir == self.dir:
                dist = (c.pos[idx] - self.pos[idx]) * self.dir
                if 0 < dist < 16.0:
                    frenar = True
                    break
                    
        self.in_intersection = False
        for ix, iz, dh, dv in intersecciones:
            if abs(self.pos[0] - ix) < 8.0 and abs(self.pos[2] - iz) < 8.0:
                self.in_intersection = True
                break
                
        if not frenar and not self.in_intersection:
            for s in semaforos_ref:
                if s.axis == self.axis and s.dir == self.dir:
                    dist = (s.linea_paro - self.pos[idx]) * self.dir
                    if 0 < dist < 15.0 and s.estado in ['ROJO', 'AMARILLO']:
                        frenar = True
                        break
                        
        if frenar:
            self.speed = 0.0
        else:
            self.speed = self.velocidad_base
            
        self.pos[idx] += self.speed
        
        if self.in_intersection and not self.girando and self.speed != 0.0 and random.random() < 0.15:
            for ix, iz, dh, dv in intersecciones:
                if abs(self.pos[0] - ix) < 4.0 and abs(self.pos[2] - iz) < 4.0:
                    if self.axis == 0 and self.dir == dh:
                        self.axis = 1
                        self.dir = dv
                        self.velocidad_base = abs(self.velocidad_base) * dv
                        self.pos[0] = ix
                        self.girando = True
                        break
                    elif self.axis == 1 and self.dir == dv:
                        self.axis = 0
                        self.dir = dh
                        self.velocidad_base = abs(self.velocidad_base) * dh
                        self.pos[2] = iz
                        self.girando = True
                        break
                        
        if not self.in_intersection:
            self.girando = False
            
        if self.axis == 0:
            if self.dir == 1 and self.pos[0] > self.lim_x:
                self.pos[0] = -self.lim_x
            elif self.dir == -1 and self.pos[0] < -self.lim_x:
                self.pos[0] = self.lim_x
        else:
            if self.dir == 1 and self.pos[2] > self.lim_z:
                self.pos[2] = -self.lim_z
            elif self.dir == -1 and self.pos[2] < -self.lim_z:
                self.pos[2] = self.lim_z
                
    def dibujar(self):
        glPushMatrix()
        glTranslatef(*self.pos)
        if self.axis == 0:
            glRotatef(90 if self.velocidad_base > 0 else -90, 0, 1, 0)
        else:
            glRotatef(0 if self.velocidad_base > 0 else 180, 0, 1, 0)
            
        glDisable(GL_TEXTURE_2D)
        glColor3fv(self.color)
        glPushMatrix()
        glTranslatef(0, 0.2, 0)
        glScalef(1.8, 0.4, 3.5)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        glColor3f(0.2, 0.2, 0.3)
        glPushMatrix()
        glTranslatef(0, 0.6, -0.2)
        glScalef(1.4, 0.45, 2.0)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        glColor3f(0.1, 0.1, 0.1)
        for rx, rz in [(-0.9, -1.0), (0.9, -1.0), (-0.9, 1.0), (0.9, 1.0)]:
            glPushMatrix()
            glTranslatef(rx, 0.15, rz)
            glScalef(0.2, 0.3, 0.6)
            graficos.dibujar_cubo_simple(1)
            glPopMatrix()
            
        glDisable(GL_LIGHTING)
        glColor3f(1, 1, 0.5)
        glPushMatrix()
        glTranslatef(0.6, 0.25, 1.76)
        glScalef(0.3, 0.15, 0.05)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-0.6, 0.25, 1.76)
        glScalef(0.3, 0.15, 0.05)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        glColor3f(1, 0, 0)
        glPushMatrix()
        glTranslatef(0.6, 0.25, -1.76)
        glScalef(0.3, 0.15, 0.05)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(-0.6, 0.25, -1.76)
        glScalef(0.3, 0.15, 0.05)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        glEnable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        glPopMatrix()

class PuntoVigilancia:
    def __init__(self, x, y, z, o):
        self.pos = np.array([x, y, z], dtype=float)
        self.activo = True
        self.radio = 3.0
        self.orden = o
        self.recolectado = False
        self.escala_animacion = 1.0

    def detectar_recoleccion(self, pd):
        if not self.recolectado and np.linalg.norm(self.pos - pd) < self.radio:
            self.recolectado = True
            return True
        return False

    def dibujar_dinamico(self):
        if not self.activo:
            return
            
        if self.recolectado:
            self.escala_animacion -= 0.15
            if self.escala_animacion <= 0:
                self.activo = False
                return
                
        t = pygame.time.get_ticks()
        
        glPushMatrix()
        glTranslatef(*self.pos)
        
        hover = math.sin(t * 0.003) * 0.5
        glTranslatef(0, hover, 0)
        glRotatef(t * 0.1, 0, 1, 0)
        
        sc = (1.0 + math.sin(t * 0.005) * 0.1) * self.escala_animacion
        glScalef(sc, sc, sc)
        
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
        if self.recolectado:
            glColor4f(1.0, 1.0, 1.0, 0.9)
        else:
            glColor4f(0.0, 1.0, 0.3, 0.6)
            
        glBegin(GL_TRIANGLES)
        glVertex3f(0, 1.5, 0)
        glVertex3f(-1, 0, 1)
        glVertex3f(1, 0, 1)
        
        glVertex3f(0, 1.5, 0)
        glVertex3f(1, 0, 1)
        glVertex3f(1, 0, -1)
        
        glVertex3f(0, 1.5, 0)
        glVertex3f(1, 0, -1)
        glVertex3f(-1, 0, -1)
        
        glVertex3f(0, 1.5, 0)
        glVertex3f(-1, 0, -1)
        glVertex3f(-1, 0, 1)
        
        glVertex3f(0, -1.5, 0)
        glVertex3f(1, 0, 1)
        glVertex3f(-1, 0, 1)
        
        glVertex3f(0, -1.5, 0)
        glVertex3f(1, 0, -1)
        glVertex3f(1, 0, 1)
        
        glVertex3f(0, -1.5, 0)
        glVertex3f(-1, 0, -1)
        glVertex3f(1, 0, -1)
        
        glVertex3f(0, -1.5, 0)
        glVertex3f(-1, 0, 1)
        glVertex3f(-1, 0, -1)
        glEnd()
        
        if not self.recolectado:
            glColor4f(0.0, 1.0, 0.0, 1.0)
        else:
            glColor4f(1.0, 1.0, 1.0, 1.0)
            
        glLineWidth(2.0)
        glBegin(GL_LINES)
        aristas = [
            ((0, 1.5, 0), (-1, 0, 1)), ((0, 1.5, 0), (1, 0, 1)), ((0, 1.5, 0), (1, 0, -1)), ((0, 1.5, 0), (-1, 0, -1)),
            ((-1, 0, 1), (1, 0, 1)), ((1, 0, 1), (1, 0, -1)), ((1, 0, -1), (-1, 0, -1)), ((-1, 0, -1), (-1, 0, 1)),
            ((0, -1.5, 0), (-1, 0, 1)), ((0, -1.5, 0), (1, 0, 1)), ((0, -1.5, 0), (1, 0, -1)), ((0, -1.5, 0), (-1, 0, -1))
        ]
        for p1, p2 in aristas:
            glVertex3f(*p1)
            glVertex3f(*p2)
        glEnd()
        
        glPushMatrix()
        glTranslatef(0, -hover - 1.0, 0)
        glRotatef(-t * 0.2, 0, 1, 0)
        glColor4f(0.0, 1.0, 0.2, 0.5)
        glBegin(GL_LINE_LOOP)
        for i in range(16):
            ang = i * (math.pi * 2 / 16)
            glVertex3f(math.cos(ang) * 2.0, 0, math.sin(ang) * 2.0)
        glEnd()
        
        glLineWidth(5.0)
        glBegin(GL_LINES)
        glColor4f(0.0, 1.0, 0.0, 0.6)
        glVertex3f(0, 0, 0)
        glColor4f(0.0, 1.0, 0.0, 0.0)
        glVertex3f(0, 300, 0)
        glEnd()
        glLineWidth(1.0)
        
        glPopMatrix()
        glDisable(GL_BLEND)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)
        glPopMatrix()

class Edificio:
    def __init__(self, x, z, an, al, la, es_comisaria=False):
        self.x = x
        self.z = z
        self.ancho = an
        self.alto = al
        self.largo = la
        self.es_comisaria = es_comisaria
        self.min_x = x - an / 2
        self.max_x = x + an / 2
        self.min_z = z - la / 2
        self.max_z = z + la / 2
        self.techo_y = al
        self.tipo_luz = (1.0, 0.7, 0.4) if random.random() > 0.5 else (0.7, 0.8, 1.0)
        if es_comisaria:
            self.tinte = (0.2, 0.4, 0.8)
        else:
            self.tinte = (random.uniform(0.6, 0.9), random.uniform(0.6, 0.9), random.uniform(0.6, 0.9))
        
    def verificar_colision(self, px, py, pz):
        if (self.min_x < px + 0.5 and px - 0.5 < self.max_x and self.min_z < pz + 0.5 and pz - 0.5 < self.max_z):
            sobre_negro = (self.x - self.ancho * 0.2 < px < self.x + self.ancho * 0.2 and self.z - self.largo * 0.2 < pz < self.z + self.largo * 0.2)
            techo_real = self.techo_y + 1.0 if sobre_negro else self.techo_y
            if py < techo_real + 0.5:
                if self.es_comisaria and py >= techo_real - 1.5:
                    return 2
                return 1
        return 0
        
    def obtener_altura(self, px, pz):
        if self.min_x < px < self.max_x and self.min_z < pz < self.max_z:
            sobre_negro = (self.x - self.ancho * 0.2 < px < self.x + self.ancho * 0.2 and self.z - self.largo * 0.2 < pz < self.z + self.largo * 0.2)
            if sobre_negro:
                return self.techo_y + 1.0
            return self.techo_y
        return 0.0
        
    def dibujar(self):
        glPushMatrix()
        glTranslatef(self.x, 0.1, self.z)
        glScalef(self.ancho + 1.5, 0.2, self.largo + 1.5)
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.2, 0.2, 0.2)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        alt_b = 2.5
        tex_base = graficos.texturas.get('comisaria') if self.es_comisaria else graficos.texturas.get('pared')
        glColor3f(self.tinte[0] * 0.6, self.tinte[1] * 0.6, self.tinte[2] * 0.6)
        graficos.dibujar_cubo_texturizado(self.x, 0, self.z, self.ancho, alt_b, self.largo, tex_base, self.ancho / 4, 1.0)
        
        alt_s = self.alto - alt_b
        yi = alt_b
        tex_alto = graficos.texturas.get('comisaria') if self.es_comisaria else graficos.texturas.get('ventanas')
        glColor3fv(self.tinte)
        glMaterialfv(GL_FRONT, GL_EMISSION, [self.tipo_luz[0] * 0.3, self.tipo_luz[1] * 0.3, self.tipo_luz[2] * 0.3, 1.0])
        graficos.dibujar_cubo_texturizado(self.x, yi, self.z, self.ancho, alt_s, self.largo, tex_alto, self.ancho / 4, alt_s / 4)
        glMaterialfv(GL_FRONT, GL_EMISSION, [0, 0, 0, 1])
        
        if self.es_comisaria:
            tex_metal = graficos.texturas.get('metal')
            if tex_metal:
                glEnable(GL_TEXTURE_2D)
                glBindTexture(GL_TEXTURE_2D, tex_metal)
                glColor3f(1.0, 1.0, 1.0)
                
                glEnable(GL_POLYGON_OFFSET_FILL)
                glPolygonOffset(-2.0, -2.0)
                
                glBegin(GL_QUADS)
                glNormal3f(0, 1, 0)
                
                escala = 10.0
                x1 = self.x - self.ancho / 2
                x2 = self.x + self.ancho / 2
                z1 = self.z + self.largo / 2
                z2 = self.z - self.largo / 2
                y = self.alto
                
                glTexCoord2f(x1 / escala, z1 / escala)
                glVertex3f(x1, y, z1)
                glTexCoord2f(x2 / escala, z1 / escala)
                glVertex3f(x2, y, z1)
                glTexCoord2f(x2 / escala, z2 / escala)
                glVertex3f(x2, y, z2)
                glTexCoord2f(x1 / escala, z2 / escala)
                glVertex3f(x1, y, z2)
                glEnd()
                
                glDisable(GL_POLYGON_OFFSET_FILL)
                glDisable(GL_TEXTURE_2D)
                
            graficos.dibujar_cubo_texturizado(self.x, self.alto, self.z, self.ancho * 0.4, 1.0, self.largo * 0.4, tex_metal, 1.0, 1.0)
        else:
            glPushMatrix()
            glTranslatef(self.x, self.alto, self.z)
            glDisable(GL_TEXTURE_2D)
            glColor3f(0.15, 0.15, 0.15)
            glPushMatrix()
            glTranslatef(0, 0.5, 0)
            glScalef(self.ancho * 0.4, 1.0, self.largo * 0.4)
            graficos.dibujar_cubo_simple(1)
            glPopMatrix()
            glPopMatrix()

class Dron:
    def __init__(self, pos):
        self.posicion = np.array(pos, dtype=float)
        self.velocidad = np.array([0.0, 0.0, 0.0], dtype=float)
        self.rotacion = 0.0
        self.estado = "EN_MISION"
        self.sectores_verificados = 0
        self.tiempo_inicio = 0
        self.tiempo_final = 0
        self.mensaje_hud = ""
        self.tiempo_mensaje = 0
        self.luces = 0
        self.bateria = BATERIA_DRON
        self.ruido_camara = [0, 0]
        self.alerta_activa = False
        self.npcs_totales = 0
        self.ladrones_totales = 0
        self.ladrones_arrestados = 0
        self.lads_to_arrest = []
        self.registro_sectores = []
        self.registro_arrestos = []
        self.bateria_consumida = 0.0
        self.ultimo_sector_alerta = "N/A"
        self.tipo_alerta = ""
        self.dist_alerta = 0.0

    def actualizar(self, inp, rc, edif, pts, npcs):
        if self.estado != "EN_MISION":
            return
            
        self.rotacion += (rc - self.rotacion) * 0.15
        r = math.radians(rc)
        s = math.sin(r)
        c = math.cos(r)
        
        ax = (c * inp[0] - s * inp[2]) * ACELERACION
        az = (-s * inp[0] - c * inp[2]) * ACELERACION
        
        self.velocidad[0] += ax
        self.velocidad[2] += az
        self.velocidad[1] += inp[1] * ACELERACION
        
        if inp[1] <= 0:
            self.velocidad[1] -= GRAVEDAD
            
        norma_vel = np.linalg.norm(self.velocidad)
        if norma_vel > VELOCIDAD_MAXIMA:
            self.velocidad = (self.velocidad / norma_vel) * VELOCIDAD_MAXIMA
            
        self.velocidad *= FRICCION_AIRE
        nxt = self.posicion + self.velocidad
        land = False
        
        consumo = 0.02 + (norma_vel * 0.01)
        self.bateria -= consumo
        
        if self.bateria <= 0:
            self.estado = "BATERIA_AGOTADA"
            self.tiempo_final = (pygame.time.get_ticks() - self.tiempo_inicio) / 1000.0
            
        self.ruido_camara = [random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02)]
        self.ladrones_arrestados = len([n for n in npcs if n.tipo == 'ladron' and getattr(n, 'capturado', False)])
        
        for n in npcs:
            if getattr(n, 'detectado', False) and not getattr(n, 'capturado', False):
                if np.linalg.norm(self.posicion - (n.pos + np.array([0, 1.5, 0]))) < 2.0:
                    self.estado = "ROBADO"
                    self.tiempo_final = (pygame.time.get_ticks() - self.tiempo_inicio) / 1000.0
                    return
                    
        for p in pts:
            if p.detectar_recoleccion(self.posicion):
                self.sectores_verificados += 1
                self.mensaje_hud = f"SECTOR {p.orden} OK"
                self.tiempo_mensaje = 90
                t_actual = (pygame.time.get_ticks() - self.tiempo_inicio) / 1000.0
                self.registro_sectores.append({'orden': p.orden, 'x': p.pos[0], 'z': p.pos[2], 't': t_actual})
                
                lads_aqui = [n for n in npcs if n.tipo == 'ladron' and not getattr(n, 'capturado', False) and math.hypot(n.pos[0] - p.pos[0], n.pos[2] - p.pos[2]) < 35.0]
                if lads_aqui:
                    self.alerta_activa = True
                    self.ultimo_sector_alerta = p.orden
                    for l in lads_aqui:
                        l.detectado = True
                    self.lads_to_arrest.extend(lads_aqui)
                    
        for e in edif:
            col = e.verificar_colision(*nxt)
            if col == 1:
                self.estado = "COLISION"
                self.tiempo_final = (pygame.time.get_ticks() - self.tiempo_inicio) / 1000.0
            elif col == 2:
                land = True
                h = e.obtener_altura(nxt[0], nxt[2]) + 0.2
                if nxt[1] < h:
                    nxt[1] = h
                    self.velocidad[1] = max(0, self.velocidad[1])
                self.velocidad[0] *= 0.9
                self.velocidad[2] *= 0.9
                if np.linalg.norm(self.velocidad) < 0.1 and self.sectores_verificados >= len(pts):
                    self.estado = "MISION_COMPLETA"
                    self.tiempo_final = (pygame.time.get_ticks() - self.tiempo_inicio) / 1000.0
                    
        if nxt[1] < 0.2 and not land:
            self.estado = "COLISION"
            self.tiempo_final = (pygame.time.get_ticks() - self.tiempo_inicio) / 1000.0
            
        if self.estado == "EN_MISION":
            self.posicion = nxt
            
        if self.tiempo_mensaje > 0:
            self.tiempo_mensaje -= 1

    def dibujar(self, edificios):
        h_sombra = 0
        for e in edificios:
            h_sombra = max(h_sombra, e.obtener_altura(self.posicion[0], self.posicion[2]))
            
        op = max(0.0, 0.6 - ((self.posicion[1] - h_sombra) * 0.05))
        if op > 0:
            graficos.dibujar_sombra(self.posicion[0], h_sombra, self.posicion[2], 1.0, op)
            
        glPushMatrix()
        glTranslatef(*self.posicion)
        glRotatef(self.rotacion, 0, 1, 0)
        glRotatef(self.velocidad[2] * 25, 1, 0, 0)
        glRotatef(-self.velocidad[0] * 25, 0, 0, 1)
        
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.15, 0.15, 0.15)
        glPushMatrix()
        glScalef(0.4, 0.12, 0.4)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        for mx, mz in [(-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4)]:
            glPushMatrix()
            glTranslatef(mx / 2, 0, mz / 2)
            glRotatef(45 if mx * mz > 0 else -45, 0, 1, 0)
            glScalef(0.6, 0.05, 0.05)
            graficos.dibujar_cubo_simple(1)
            glPopMatrix()
            
            glPushMatrix()
            glTranslatef(mx, 0.05, mz)
            glColor3f(0.3, 0.3, 0.3)
            glScalef(0.1, 0.1, 0.1)
            graficos.dibujar_cubo_simple(1)
            glPopMatrix()
            
            glPushMatrix()
            glTranslatef(mx, 0.05, mz)
            glColor3f(0.8, 0.8, 0.8)
            glRotatef(pygame.time.get_ticks() * 1.5, 0, 1, 0)
            glScalef(0.35, 0.01, 0.04)
            graficos.dibujar_cubo_simple(1)
            glPopMatrix()
            
        t = pygame.time.get_ticks() % 500
        is_red = t < 250
        
        glDisable(GL_LIGHTING)
        if is_red:
            glColor3f(1, 0, 0)
        else:
            glColor3f(0, 0, 1)
            
        glPushMatrix()
        glTranslatef(-0.4, 0, 0.4)
        glScalef(0.08, 0.08, 0.08)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        if is_red:
            glColor3f(0, 0, 1)
        else:
            glColor3f(1, 0, 0)
            
        glPushMatrix()
        glTranslatef(0.4, 0, 0.4)
        glScalef(0.08, 0.08, 0.08)
        graficos.dibujar_cubo_simple(1)
        glPopMatrix()
        
        glEnable(GL_LIGHT1)
        luz_pos = [0, 0, 0, 1]
        luz_dir = [0, -1, 0]
        glLightfv(GL_LIGHT1, GL_POSITION, luz_pos)
        glLightfv(GL_LIGHT1, GL_SPOT_DIRECTION, luz_dir)
        glLightf(GL_LIGHT1, GL_SPOT_CUTOFF, 35.0)
        glLightf(GL_LIGHT1, GL_SPOT_EXPONENT, 2.0)
        glLightfv(GL_LIGHT1, GL_DIFFUSE, [1.0, 1.0, 0.8, 1.0])
        glLightfv(GL_LIGHT1, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
        glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, 1.0)
        glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, 0.05)
        
        glEnable(GL_LIGHT2)
        glLightfv(GL_LIGHT2, GL_POSITION, [0.0, 0.0, 0.0, 1.0])
        color_dinamico = [0.25, 0.0, 0.0, 1.0] if is_red else [0.0, 0.0, 0.25, 1.0]
        glLightfv(GL_LIGHT2, GL_DIFFUSE, color_dinamico)
        glLightfv(GL_LIGHT2, GL_SPECULAR, color_dinamico)
        glLightf(GL_LIGHT2, GL_CONSTANT_ATTENUATION, 1.0)
        glLightf(GL_LIGHT2, GL_LINEAR_ATTENUATION, 0.15)
        glLightf(GL_LIGHT2, GL_QUADRATIC_ATTENUATION, 0.02)
        
        glEnable(GL_TEXTURE_2D)
        glPopMatrix()

class Lluvia:
    def __init__(self, num_particulas=2000):
        self.particulas = []
        for _ in range(num_particulas):
            x = random.uniform(-500, 500)
            y = random.uniform(200, 600)
            z = random.uniform(-500, 500)
            velocidad = random.uniform(2.0, 4.0)
            self.particulas.append([x, y, z, velocidad])

    def actualizar(self, cam_pos):
        for p in self.particulas:
            p[1] -= p[3]
            if p[1] < 0 or p[1] < cam_pos[1] - 50:
                p[0] = cam_pos[0] + random.uniform(-300, 300)
                p[2] = cam_pos[2] + random.uniform(-300, 300)
                p[1] = cam_pos[1] + random.uniform(100, 300)

    def dibujar(self):
        glDisable(GL_LIGHTING)
        glDisable(GL_TEXTURE_2D)
        glColor4f(0.6, 0.7, 1.0, 0.5)
        glBegin(GL_LINES)
        for p in self.particulas:
            glVertex3f(p[0], p[1], p[2])
            glVertex3f(p[0], p[1] - 2.0, p[2])
        glEnd()
        glEnable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)