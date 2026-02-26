import random
import numpy as np
from entidades import Semaforo, Coche, PuntoVigilancia, Arbol, Civil, Edificio

def generar_escenario():
    tc = 24
    cols = 30
    filas = 30
    xo = -(cols * tc) / 2
    zi = (filas * tc) / 2
    
    grid = [['E' for _ in range(cols)] for _ in range(filas)]
    pistas_x = [3, 10, 17, 24]
    pistas_z = [3, 10, 17, 24]
    dir_h = {3: 1, 10: -1, 17: 1, 24: -1}
    dir_v = {3: 1, 10: -1, 17: 1, 24: -1}
    
    for j in pistas_x:
        for i in range(cols):
            grid[j][i] = 'P'
            
    for i in pistas_z:
        for j in range(filas):
            grid[j][i] = 'P'
            
    cx = cols // 2
    cz = filas // 2
    comisaria_colocada = False
    
    for radio in range(cols):
        if comisaria_colocada:
            break
        for i in range(max(0, cx - radio), min(cols - 1, cx + radio + 1)):
            if comisaria_colocada:
                break
            for j in range(max(0, cz - radio), min(filas - 1, cz + radio + 1)):
                if grid[j][i] == 'E' and grid[j+1][i] == 'E' and grid[j][i+1] == 'E' and grid[j+1][i+1] == 'E':
                    adyacente_pista = False
                    
                    if j > 0 and (grid[j-1][i] == 'P' or grid[j-1][i+1] == 'P'):
                        adyacente_pista = True
                    if j + 2 < filas and (grid[j+2][i] == 'P' or grid[j+2][i+1] == 'P'):
                        adyacente_pista = True
                    if i > 0 and (grid[j][i-1] == 'P' or grid[j+1][i-1] == 'P'):
                        adyacente_pista = True
                    if i + 2 < cols and (grid[j][i+2] == 'P' or grid[j+1][i+2] == 'P'):
                        adyacente_pista = True
                        
                    if adyacente_pista:
                        grid[j][i] = 'C_MAIN'
                        grid[j+1][i] = 'C_SUB'
                        grid[j][i+1] = 'C_SUB'
                        grid[j+1][i+1] = 'C_SUB'
                        comisaria_colocada = True
                        break

    num_parques = 15
    parques = 0
    intentos = 0
    
    while parques < num_parques and intentos < 1000:
        rx = random.randint(0, cols - 1)
        rz = random.randint(0, filas - 1)
        intentos += 1
        
        if grid[rz][rx] == 'E':
            adyacente = False
            for dx, dz in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx = rx + dx
                nz = rz + dz
                if 0 <= nx < cols and 0 <= nz < filas and grid[nz][nx] == 'P':
                    adyacente = True
                    break
                    
            valido = adyacente
            for i in range(cols):
                for j in range(filas):
                    if grid[j][i] == 'K' and abs(rx - i) < 3 and abs(rz - j) < 3:
                        valido = False
                        
            if valido:
                grid[rz][rx] = 'K'
                parques += 1
                
    ed = []
    pt = []
    npc = []
    sn = []
    ar = []
    coc = []
    sem = []
    inters = []
    
    total_npc_target = num_parques * random.randint(3, 5)
    target_ladrones = int(total_npc_target * random.uniform(0.3, 0.5))
    ladrones_creados = 0
    comisaria_pos = None
    
    for i in range(cols):
        for j in range(filas):
            wx = xo + (i * tc)
            wz = zi - (j * tc)
            tipo = grid[j][i]
            
            if tipo == 'P':
                es_int = (i in pistas_z) and (j in pistas_x)
                if es_int:
                    inters.append((wx, wz, dir_h[j], dir_v[i]))
                    if dir_h[j] == 1:
                        sem.append(Semaforo(wx - 10, wz + 6, 0, 1))
                    else:
                        sem.append(Semaforo(wx + 10, wz - 6, 0, -1))
                        
                    if dir_v[i] == 1:
                        sem.append(Semaforo(wx - 6, wz - 10, 1, 1))
                    else:
                        sem.append(Semaforo(wx + 6, wz + 10, 1, -1))
                else:
                    if j in pistas_x and random.random() < 0.35:
                        coc.append(Coche(wx + random.uniform(-10, 10), wz, 0, dir_h[j], (cols * tc) / 2, (filas * tc) / 2))
                    if i in pistas_z and random.random() < 0.35:
                        coc.append(Coche(wx, wz + random.uniform(-10, 10), 1, dir_v[i], (cols * tc) / 2, (filas * tc) / 2))
                        
            elif tipo == 'K':
                pt.append(PuntoVigilancia(wx, random.uniform(8, 15), wz, len(pt) + 1))
                for _ in range(random.randint(3, 5)):
                    ar.append(Arbol(wx + random.uniform(-8, 8), wz + random.uniform(-8, 8)))
                    tipo_npc = 'normal'
                    if ladrones_creados < target_ladrones:
                        tipo_npc = 'ladron'
                        ladrones_creados += 1
                    npc.append(Civil(wx, wz, tc, tipo_npc))
                    
            elif tipo == 'E':
                ed.append(Edificio(wx, wz, 22, random.randint(15, 35), 22))
                
            elif tipo == 'C_MAIN':
                ed.append(Edificio(wx + tc / 2, wz - tc / 2, 2 * tc, 18, 2 * tc, True))
                comisaria_pos = [wx + tc / 2, 18.2, wz - tc / 2]
                
    if ladrones_creados == 0 and len(npc) > 0:
        npc[0].tipo = 'ladron'
        npc[0].color_camisa = (0.05, 0.05, 0.05)
        npc[0].color_pantalon = (0.02, 0.02, 0.02)
        ladrones_creados += 1
        
    for _ in range(ladrones_creados):
        pol = Civil(comisaria_pos[0], comisaria_pos[2], tc, 'policia')
        pol.estado_policia = 'base'
        pol.pos = np.array([comisaria_pos[0] + random.uniform(-5, 5), 0.0, comisaria_pos[2] + random.uniform(-5, 5)])
        pol.velocidad = np.array([0.0, 0.0, 0.0])
        npc.append(pol)
        
    return ed, pt, npc, sn, ar, coc, sem, cols, filas, tc, xo, zi, pistas_x, pistas_z, dir_h, dir_v, inters, comisaria_pos, grid