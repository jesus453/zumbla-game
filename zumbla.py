import pygame 
import random 
import math 

ancho = 800; 
alto = 600; 
pygame.init() 
pantalla = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("mi zumbla paso 2 - ranita")
reloj = pygame.time.Clock()
fuente = pygame.font.SysFont(None, 36)

#Colores de la pelotas 
rojo = (200, 50, 50)
verde = (50, 200, 50) 
azul = (50, 100, 255) 
morado = (180, 50, 220)
amarillo = (255, 220, 0)
Colores = [rojo, verde, azul, morado, amarillo] 

#Camino 
puntos_camino = [
    (50, 100), (300, 100), (500, 100), (700, 100), 
    (700, 250), 
    (500, 250), (300, 250), (100, 250), 
    (100, 400), 
    (300, 400), (500, 400), (700, 400), 
    (700, 550), (500, 550)
]

def crear_camino_suave(puntos, pasos=140):
    camino = [] 
    for i in range(len(puntos) - 1): 
        x1, y1 = puntos[i] 
        x2, y2 = puntos[i+1] 
        for j in range(pasos): 
            t = j / pasos
            x = x1 + (x2 - x1) * t 
            y = y1 + (y2 - y1) * t
            camino.append((x,y))
    return camino 
camino = crear_camino_suave(puntos_camino) 

# 2 Pelotitas 
pelotas = [] 
total = 40
for i in range (total): 
    pelotas.append({
        'distancia': (i - total) * 31, 
        'color' : random.choice(Colores)
    })
velocidad = 0.35

#ranita 
rana_x = 400
rana_y = 300
color_actual = random.choice(Colores) 
color_siguiente = random.choice(Colores)
disparos = [] 
puntos = 0 
perdio = False
gano = False
por_generar = 60

def revisar_explosion(): 
    global puntos 
    i = 0 
    while i < len(pelotas): 
        j = i 
        while j < len(pelotas) and pelotas[j]['color'] == pelotas[i]['color']:
            j += 1 
        cantidad = j - i 
        if cantidad >= 3: 
            for _ in range(cantidad): 
                pelotas.pop(i)
            puntos += cantidad * 100 
            return True
        i = j 
    return False

# Bucle de juego 
corriendo = True 
while corriendo: 
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT: 
            corriendo = False 
        if evento.type == pygame.MOUSEBUTTONDOWN: 
            mouse_x, mouse_y = pygame.mouse.get_pos() 
            angulo = math.atan2(mouse_y - rana_y, mouse_x - rana_x)
            disparos.append({
                'x': rana_x, 'y': rana_y, 
                'vx': math.cos(angulo) * 9, 
                'vy': math.sin(angulo) * 9, 
                'color': color_actual
            })
            color_actual = color_siguiente 
            color_siguiente = random.choice(Colores)

    if perdio: 
        texto = fuente.render("Perdiste!!", True, (255, 255, 255))
        pantalla.blit(texto, (330, 280))
        pygame.display.flip()
        reloj.tick(60)
        continue

    if gano: 
        texto = fuente.render("Ganaste!", True, (255, 255, 255))
        pantalla.blit(texto, (330, 280)) 
        pygame.display.flip()
        reloj.tick(60)
        continue

    if por_generar == 0 and not pelotas: 
        gano = True

    #Movimiento de las bolas 
    for pelota in pelotas: 
        pelota['distancia'] += velocidad
        if pelota.get('empuje', 0) > 0: 
            extra = min(4, pelota['empuje'])
            pelota['distancia']+= extra 
            pelota['empuje'] -= extra 

    #Cerrar huecos
    for i in range(len(pelotas) - 1):
        hueco = pelotas[i+1]['distancia'] - pelotas[i]['distancia']
        if hueco > 31.5:
            extra = min(4, hueco - 31)
            for k in range(i + 1, len(pelotas)):
                pelotas[k]['distancia'] -=extra
            break




    if por_generar > 0:
        if not pelotas: 
            pelotas.append({'distancia': -31, 'color' : random.choice(Colores)})
            por_generar -=1 
        elif pelotas[0]['distancia'] >= 0: 
            pelotas.insert(0, {
                'distancia' : pelotas[0]['distancia']-31, 
                'color' : random.choice(Colores)
            })
            por_generar -= 1 

    if pelotas and pelotas[-1]['distancia']>= len(camino)-20: 
        perdio = True

    #Mover disparos y checar choque 
    for d in disparos[:]:
        d['x'] += d['vx'] 
        d['y'] += d['vy'] 
        if d['x'] < 0 or d['x'] > ancho or d['y'] < 0 or d['y'] >alto:
            disparos.remove(d) 
            continue
        for idx, pelota in enumerate(pelotas):
            indice = int(pelota['distancia'])
            if indice < len(camino): 
                px, py = camino[indice]
                dist = math.hypot(d['x'] - px, d['y'] - py)
                if dist < 30:
                    nueva_distancia = pelota['distancia']
                    for k in range(idx, len(pelotas)):
                        pelotas[k]['empuje']= pelotas[k].get('empuje', 0)+31

                    disparos.remove(d) 
                    pelotas.insert(idx, {'distancia': nueva_distancia, 'color': d['color']})
                    pelotas.sort(key=lambda p: p['distancia'])
                    revisar_explosion()
                    break

    #dibujar 
    pantalla.fill((30, 20, 40))
    pygame.draw.lines(pantalla,(100, 100, 100), False, camino, 5)

    for pelota in pelotas: 
        indice = int(pelota['distancia'])
        if 0 <= indice < len(camino): 
            x, y = camino[indice] 
            pygame.draw.circle(pantalla, pelota['color'], (int(x), int(y)), 15)
            pygame.draw.circle(pantalla, (255, 255, 255), (int(x)-5, int(y)-5), 5)

    for d in disparos: 
        pygame.draw.circle(pantalla, d['color'], (int(d['x']), int(d['y'])), 15)
        pygame.draw.circle(pantalla, (255, 255, 255), (int(d['x'])-5, int(d['y'])-5), 5)

    #dibujo ranita 
    mouse_x, mouse_y = pygame.mouse.get_pos()
    angulo = math.atan2(mouse_y - rana_y, mouse_x - rana_x)
    fin_x = rana_x + math.cos(angulo) * 40
    fin_y = rana_y + math.sin(angulo) * 40
    pygame.draw.line(pantalla, (50, 180, 50), (rana_x, rana_y), (fin_x, fin_y), 12)
    calavera_x, calavera_y = camino[-1]
    pygame.draw.circle(pantalla, (120, 120, 110), (int(calavera_x), int(calavera_y)), 28)
    pygame.draw.circle(pantalla, (50, 200, 50), (rana_x, rana_y), 30)
    pygame.draw.circle(pantalla, (255, 255, 255), (rana_x-10, rana_y-10), 8)
    pygame.draw.circle(pantalla, (255, 255, 255), (rana_x+10, rana_y-10), 8)
    pygame.draw.circle(pantalla, (0,0,0), (rana_x-10, rana_y-10), 3)
    pygame.draw.circle(pantalla, (0,0,0), (rana_x+10, rana_y-10), 3)
    pygame.draw.circle(pantalla, color_actual, (int(fin_x), int(fin_y)), 15)

    texto = fuente.render(f"Puntos: {puntos}", True, (255, 255, 255))
    pantalla.blit(texto, (10,10))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()