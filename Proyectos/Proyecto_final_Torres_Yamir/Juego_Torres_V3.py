"""
Nombre del juego: Batalla contra Kasane Teto
Integrante: José Antonio Yamir Torres Bermúdez - Licenciatura en Creatividad Digital
Fecha: Noviembre de 2026
Descripción: Juego de combate amistoso por turnos estilo RPG (Undertale) :D
"""

import math
import os
import random
import sys
import pygame

ANCHO, ALTO = 640, 480
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NEGRO = (14, 4, 8)
ROJO_GRID = (85, 14, 28)
ROJO_TETO = (230, 35, 75)
ROSA_TETO = (255, 110, 145)
ROJO_OSCURO = (65, 10, 22)
BLANCO = (255, 255, 255)
AMARILLO = (255, 220, 50)
NARANJA = (255, 120, 40)

def mostrar_reglas():
    """Muestra el titulo y una mini guia rapida."""
    print("=" * 58)
    print("         BATALLA CONTRA KASANE TETO")
    print("=" * 58)
    print("OBJETIVO:")
    print("  - Baja la guardia de Teto hasta 1 HP usando cumplidos.")
    print("  - Cuando llegue a 1 HP, elige PERDONAR para ganar.")
    print("  - Cuidado con los cumplidos trampa: activan láseres.")
    print("  - Pierdes si tu HP llega a 0.")
    print("\nCONTROLES EN VENTANA:")
    print("  - Moverse / Navegar menú: Flechas o W A S D")
    print("  - Confirmar: Z, Enter o Espacio")
    print("  - Cancelar submenú: X, Shift o Esc")
    print("=" * 58)

def pedir_configuracion():
    """Solicita y valida en consola el nombre del jugador y la dificultad que eliga"""
    while True:
        nombre = input("\nEscribe tu nombre de jugador (máx. 10 letras): ").strip()
        if not nombre:
            print("Error: el nombre no puede estar vacío.")
            continue
        nombre = nombre[:10].upper()
        break

    print("\nElige la dificultad:")
    print("  1. Normal   (Velocidad estándar, daño 5)")
    print("  2. Difícil  (Notas rápidas, daño 6)")
    print("  3. Diva     (Notas muy rápidas, daño 8)")

    while True:
        entrada = input("Ingresa una opción (1-3): ").strip()
        if not entrada:
            print("Error: no puedes dejar el campo vacío.")
            continue
        if not entrada.isdigit():
            print("Error: debes ingresar un número (1, 2 o 3), no letras.")
            continue
        dificultad = int(entrada)
        if dificultad < 1 or dificultad > 3:
            print("Error: número fuera de rango. Elige 1, 2 o 3.")
            continue
        break

    return nombre, dificultad

def preguntar_reintento():
    """Pregunta si el usuario volvera a jugar el jueguito."""
    while True:
        resp = input("\n¿Quieres volver a jugar? (S/N): ").strip().upper()
        if resp == "S":
            return True
        elif resp == "N":
            return False
        else:
            print("Opción no válida. Escribe 'S' para sí o 'N' para no.")

def obtener_fuente(fuentes, tam):
    """Obtiene o crea una fuente monoespaciada del tamaño indicado."""
    if tam not in fuentes:
        fuentes[tam] = pygame.font.SysFont("consolas,couriernew,monospace", tam, bold=True)
    return fuentes[tam]

def crear_estado_juego(nombre_jugador, dificultad):
    """Crea y devuelve el diccionario con todo el estado de una partida."""
    if dificultad == 1:
        mult_vel, dano_nota = 1.0, 5
    elif dificultad == 2:
        mult_vel, dano_nota = 1.25, 6
    else:
        mult_vel, dano_nota = 1.45, 8

    juego = {
        "corriendo": True,
        "nombre_jugador": nombre_jugador,
        "dificultad": dificultad,
        "mult_vel": mult_vel,
        "dano_nota": dano_nota,
        "estado": "INTRO",
        "turno": 0,
        "tiempo_global": 0.0,
        "sacudida": 0.0,
        "teto_hp_max": 75,
        "teto_hp": 75,
        "teto_sonrojo": 0.0,
        "teto_enojada": False,
        "teto_golpe_anim": 0.0,
        "ultimo_cumplido": -1,
        "dano_flotante": "",
        "color_dano_flotante": AMARILLO,
        "dano_y": 0.0,
        "dano_timer": 0.0,
        "jugador_hp_max": 35,
        "jugador_hp": 35,
        "alma_x": 320.0,
        "alma_y": 312.0,
        "alma_vel": 185.0,
        "invuln": 0.0,
        "caja_actual": [40.0, 240.0, 560.0, 145.0],
        "caja_objetivo": [40.0, 240.0, 560.0, 145.0],
        "notas": [],
        "tiempo_ataque": 0.0,
        "spawn_timer": 0.0,
        "patron_actual": 0,
        "texto_completo": "",
        "texto_visible": "",
        "indice_texto": 0.0,
        "vel_texto": 48.0,
        "botones": ["ELOGIAR", "OBJETO", "PERDONAR"],
        "boton_sel": 0,
        "submenu_tipo": "",
        "submenu_sel": 0,
        "cumplidos": [
            {
                "nombre": "Que rojo tan genial!",
                "dano": 19,
                "trampa": False,
                "respuesta": "¡Hmph! ¡Pues claro que este rojo es genial! ¡Es mi color estrella!",
            },
            {
                "nombre": "Gran Vocaloid!",
                "dano": 0,
                "trampa": True,
                "respuesta": "¡¿V-VOCALOID?! ¡No soy una Vocaloid, soy una quimera UTAU! ¡Ahora verás!",
            },
            {
                "nombre": "Eres grandiosa!",
                "dano": 0,
                "trampa": True,
                "respuesta": "¡¿Grandiosa?! ¡¿Lo dices por ese meme tonto sobre mi peso, verdad?!",
            },
            {
                "nombre": "Coletas Taladro!?",
                "dano": 19,
                "trampa": False,
                "respuesta": "¡¿Coletas taladro?! ¡Son un peinado elegante! ...P-Pero gracias.",
            },
            {
                "nombre": "Canto muy peculiar!",
                "dano": 19,
                "trampa": False,
                "respuesta": "¡¿Peculiar?! ¡Querrás decir único y lleno de personalidad!",
            },
            {
                "nombre": "Ritmo contagioso!",
                "dano": 18,
                "trampa": False,
                "respuesta": "¡Obvio! ¡Nadie puede resistirse a mi tempo en el escenario! ¡Ehehe~!",
            },
        ],
        "objetos": [
            {"nombre": "Baguette", "cura": 15, "usos": 1, "desc": "Crujiente y recién horneada (+15 HP)."},
            {"nombre": "Soda Fría", "cura": 10, "usos": 2, "desc": "Burbujeante y bien helada (+10 HP)."},
        ],
    }

    poner_texto(
        juego,
        f"* ¡Hola {nombre_jugador}! ¡Soy Kasane Teto, la diva quimera!\n"
        "* ¡Veamos si puedes seguir el ritmo!",
    )
    return juego

def poner_texto(juego, mensaje):
    """Reinicia el efecto de maquina de escribir con cada nuevo mensaje."""
    juego["texto_completo"] = mensaje
    juego["texto_visible"] = ""
    juego["indice_texto"] = 0.0

def iniciar_ataque(juego):
    """Prepara la caja de combate y el patrón de notas musicales."""
    juego["estado"] = "ESQUIVAR"
    juego["caja_objetivo"] = [215.0, 232.0, 210.0, 155.0]
    juego["alma_x"] = 320.0
    juego["alma_y"] = 310.0
    juego["notas"] = []
    juego["spawn_timer"] = 0.0
    juego["tiempo_ataque"] = 5.5
    juego["patron_actual"] = juego["turno"] % 3

def actualizar_esquivar(juego, dt):
    """Actualiza el movimiento del alma, los proyectiles y las colisiones."""
    juego["tiempo_ataque"] -= dt
    juego["spawn_timer"] -= dt

    teclas = pygame.key.get_pressed()
    dx = (teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])
    dy = (teclas[pygame.K_DOWN] or teclas[pygame.K_s]) - (teclas[pygame.K_UP] or teclas[pygame.K_w])

    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071

    juego["alma_x"] += dx * juego["alma_vel"] * dt
    juego["alma_y"] += dy * juego["alma_vel"] * dt

    bx, by, bw, bh = juego["caja_actual"]
    margen = 12
    juego["alma_x"] = max(bx + margen, min(bx + bw - margen, juego["alma_x"]))
    juego["alma_y"] = max(by + margen, min(by + bh - margen, juego["alma_y"]))

    # Generación de notas musicales según el patrón
    if juego["spawn_timer"] <= 0 and juego["tiempo_ataque"] > 0.6:
        patron = juego["patron_actual"]
        vel_base = 115.0 * juego["mult_vel"]

        if patron == 0:
            # Lluvia de notas desde arriba
            juego["spawn_timer"] = max(0.22, 0.36 / juego["mult_vel"])
            nx = random.uniform(bx + 14, bx + bw - 14)
            juego["notas"].append({
                "x": nx,
                "y": by - 10,
                "vx": random.uniform(-20, 20),
                "vy": vel_base + random.uniform(0, 35),
                "radio": 7,
                "color": ROSA_TETO,
            })
        elif patron == 1:
            # Notas laterales alternadas
            juego["spawn_timer"] = max(0.26, 0.42 / juego["mult_vel"])
            desde_izq = random.choice([True, False])
            nx = bx - 10 if desde_izq else bx + bw + 10
            vx = vel_base * 1.1 if desde_izq else -vel_base * 1.1
            ny = random.uniform(by + 16, by + bh - 16)
            juego["notas"].append({
                "x": nx,
                "y": ny,
                "vx": vx,
                "vy": random.uniform(-18, 18),
                "radio": 7,
                "color": BLANCO,
            })
        else:
            # Notas dirigidas hacia el jugador desde los bordes
            juego["spawn_timer"] = max(0.30, 0.48 / juego["mult_vel"])
            borde = random.choice(["arriba", "izq", "der"])
            if borde == "arriba":
                nx, ny = random.uniform(bx + 10, bx + bw - 10), by - 10
            elif borde == "izq":
                nx, ny = bx - 10, random.uniform(by + 10, by + bh - 10)
            else:
                nx, ny = bx + bw + 10, random.uniform(by + 10, by + bh - 10)

            ang = math.atan2(juego["alma_y"] - ny, juego["alma_x"] - nx)
            juego["notas"].append({
                "x": nx,
                "y": ny,
                "vx": math.cos(ang) * vel_base * 1.05,
                "vy": math.sin(ang) * vel_base * 1.05,
                "radio": 7,
                "color": AMARILLO,
            })

    # Mover notas y verificar colisiones
    notas_activas = []
    for nota in juego["notas"]:
        nota["x"] += nota["vx"] * dt
        nota["y"] += nota["vy"] * dt

        if bx - 40 <= nota["x"] <= bx + bw + 40 and by - 40 <= nota["y"] <= by + bh + 40:
            notas_activas.append(nota)

        if juego["invuln"] <= 0:
            dist = math.hypot(nota["x"] - juego["alma_x"], nota["y"] - juego["alma_y"])
            if dist < nota["radio"] + 6:
                juego["jugador_hp"] = max(0, juego["jugador_hp"] - juego["dano_nota"])
                juego["invuln"] = 1.0
                juego["sacudida"] = 8.0

                if juego["jugador_hp"] <= 0:
                    juego["estado"] = "DERROTA"
                    juego["caja_objetivo"] = [40.0, 240.0, 560.0, 145.0]
                    poner_texto(
                        juego,
                        "* Tu HP llegó a 0... ¡El ritmo de Teto fue demasiado fuerte!\n"
                        "* Teto: '¡Buen intento! ¡Practica un poco y vuelve!'  [Pulsa Z/Enter]",
                    )
                    return

    juego["notas"] = notas_activas

    if juego["tiempo_ataque"] <= 0:
        juego["turno"] += 1
        juego["teto_enojada"] = False
        juego["estado"] = "MENU"
        juego["caja_objetivo"] = [40.0, 240.0, 560.0, 145.0]
        if juego["teto_hp"] <= 1:
            poner_texto(juego, "* La guardia de Kasane Teto bajó al mínimo. ¡Ya puedes PERDONARLA!")
        else:
            frases = [
                "* Kasane Teto ajusta sus coletas con nerviosismo.",
                "* Una melodía pegajosa resuena en todo el escenario.",
                "* Teto intenta parecer seria, pero sus mejillas están rojas.",
                "* ¡Teto tararea su canción favorita mientras te observa!",
            ]
            poner_texto(juego, random.choice(frases))

def actualizar(juego, dt):
    """Actualiza animaciones, caja de diálogo, texto visible y combate."""
    juego["tiempo_global"] += dt

    if juego["sacudida"] > 0:
        juego["sacudida"] = max(0.0, juego["sacudida"] - dt * 25.0)
    if juego["invuln"] > 0:
        juego["invuln"] = max(0.0, juego["invuln"] - dt)
    if juego["teto_golpe_anim"] > 0:
        juego["teto_golpe_anim"] = max(0.0, juego["teto_golpe_anim"] - dt)
    if juego["dano_timer"] > 0:
        juego["dano_timer"] = max(0.0, juego["dano_timer"] - dt)
        juego["dano_y"] -= 28.0 * dt

    for i in range(4):
        juego["caja_actual"][i] += (juego["caja_objetivo"][i] - juego["caja_actual"][i]) * min(1.0, dt * 12.0)

    if len(juego["texto_visible"]) < len(juego["texto_completo"]):
        juego["indice_texto"] += juego["vel_texto"] * dt
        juego["texto_visible"] = juego["texto_completo"][: int(juego["indice_texto"])]

    if juego["estado"] == "ESQUIVAR":
        actualizar_esquivar(juego, dt)

def manejar_tecla(juego, key):
    """Recibe las teclas presionadas en el entorno (los menus y todo lo demas)."""
    confirmar = key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE)
    cancelar = key in (pygame.K_x, pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_ESCAPE)

    if confirmar and len(juego["texto_visible"]) < len(juego["texto_completo"]):
        juego["texto_visible"] = juego["texto_completo"]
        return

    if juego["estado"] in ("VICTORIA", "DERROTA"):
        if confirmar or key == pygame.K_r:
            juego["corriendo"] = False
        return

    if juego["estado"] == "INTRO":
        if confirmar:
            juego["estado"] = "MENU"
            poner_texto(juego, "* ¡Kasane Teto bloquea el paso con una sonrisa confiada!")

    elif juego["estado"] == "MENU":
        if key in (pygame.K_LEFT, pygame.K_a):
            juego["boton_sel"] = (juego["boton_sel"] - 1) % len(juego["botones"])
        elif key in (pygame.K_RIGHT, pygame.K_d):
            juego["boton_sel"] = (juego["boton_sel"] + 1) % len(juego["botones"])
        elif confirmar:
            opcion = juego["botones"][juego["boton_sel"]]
            if opcion in ("ELOGIAR", "OBJETO"):
                juego["estado"] = "SUBMENU"
                juego["submenu_tipo"] = opcion
                juego["submenu_sel"] = 0
            elif opcion == "PERDONAR":
                if juego["teto_hp"] <= 1:
                    juego["estado"] = "VICTORIA"
                    juego["caja_objetivo"] = [40.0, 240.0, 560.0, 145.0]
                    poner_texto(
                        juego,
                        "* ¡Perdonaste a Kasane Teto!\n"
                        "* Teto: '¡Acepto tu tregua! ¡Cantemos juntos la próxima!'  [Pulsa Z/Enter]",
                    )
                else:
                    juego["estado"] = "REACCION"
                    poner_texto(juego, "* Teto: '¡Todavía no termino mi canción! ¡Demuéstrame lo que tienes!'")

    elif juego["estado"] == "SUBMENU":
        if cancelar:
            juego["estado"] = "MENU"
            return

        if juego["submenu_tipo"] == "ELOGIAR":
            total = len(juego["cumplidos"])
            if key in (pygame.K_UP, pygame.K_w):
                juego["submenu_sel"] = (juego["submenu_sel"] - 2) % total
            elif key in (pygame.K_DOWN, pygame.K_s):
                juego["submenu_sel"] = (juego["submenu_sel"] + 2) % total
            elif key in (pygame.K_LEFT, pygame.K_a):
                juego["submenu_sel"] = (juego["submenu_sel"] - 1) % total
            elif key in (pygame.K_RIGHT, pygame.K_d):
                juego["submenu_sel"] = (juego["submenu_sel"] + 1) % total
            elif confirmar:
                elegido = juego["cumplidos"][juego["submenu_sel"]]
                if elegido["trampa"]:
                    juego["teto_enojada"] = True
                    juego["teto_golpe_anim"] = 0.6
                    juego["sacudida"] = 7.0
                    juego["dano_flotante"] = "Miss..."
                    juego["color_dano_flotante"] = BLANCO
                    juego["dano_y"] = 110.0
                    juego["dano_timer"] = 1.3
                    juego["estado"] = "REACCION"
                    poner_texto(juego, f"* Le dices: '{elegido['nombre']}'.\n* Teto: '{elegido['respuesta']}'")
                else:
                    juego["teto_enojada"] = False
                    dano = elegido["dano"]
                    if juego["submenu_sel"] == juego["ultimo_cumplido"]:
                        dano = max(10, dano // 2)
                        msg = "* ¡Ya usaste ese cumplido!\n* Teto: '¡N-No funcionará dos veces... b-baka!'"
                    else:
                        msg = f"* Le dices: '{elegido['nombre']}'.\n* Teto: '{elegido['respuesta']}'"

                    juego["ultimo_cumplido"] = juego["submenu_sel"]
                    hp_antes = juego["teto_hp"]
                    juego["teto_hp"] = max(1, juego["teto_hp"] - dano)
                    dano_real = hp_antes - juego["teto_hp"]

                    juego["teto_sonrojo"] = min(1.0, juego["teto_sonrojo"] + 0.25)
                    juego["teto_golpe_anim"] = 0.45
                    juego["sacudida"] = 5.0
                    juego["dano_flotante"] = f"-{dano_real}!" if dano_real > 0 else "1 HP"
                    juego["color_dano_flotante"] = AMARILLO
                    juego["dano_y"] = 110.0
                    juego["dano_timer"] = 1.2
                    juego["estado"] = "REACCION"
                    poner_texto(juego, msg)

        elif juego["submenu_tipo"] == "OBJETO":
            if key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                juego["submenu_sel"] = (juego["submenu_sel"] + 1) % len(juego["objetos"])
            elif confirmar:
                item = juego["objetos"][juego["submenu_sel"]]
                if item["usos"] > 0:
                    item["usos"] -= 1
                    juego["jugador_hp"] = min(juego["jugador_hp_max"], juego["jugador_hp"] + item["cura"])
                    juego["estado"] = "REACCION"
                    poner_texto(juego, f"* Usaste {item['nombre']}. ¡Recuperaste {item['cura']} HP!")
                else:
                    juego["estado"] = "REACCION"
                    poner_texto(juego, "* ¡Ya no te queda de eso en el bolsillo!")

    elif juego["estado"] == "REACCION":
        if confirmar:
            iniciar_ataque(juego)

def dibujar_texto(surf, fuentes, texto, pos, color=BLANCO, tam=20, centrado=False, ancho_max=None, borde=False):
    """Dibuja texto en pantalla con salto de línea automático y borde opcional. (para que se vea bonito obvioo UvU)"""
    fuente = obtener_fuente(fuentes, tam)
    lineas = []

    for parrafo in texto.split("\n"):
        if ancho_max is None:
            lineas.append(parrafo)
        else:
            actual = ""
            for palabra in parrafo.split(" "):
                prueba = f"{actual} {palabra}".strip()
                if fuente.size(prueba)[0] <= ancho_max:
                    actual = prueba
                else:
                    if actual:
                        lineas.append(actual)
                    actual = palabra
            lineas.append(actual)

    y_off = 0
    salto = int(fuente.get_linesize() * 1.35)
    for linea in lineas:
        if not linea:
            y_off += salto
            continue
        render = fuente.render(linea, True, color)
        rect = render.get_rect()
        if centrado:
            rect.center = (int(pos[0]), int(pos[1] + y_off))
        else:
            rect.topleft = (int(pos[0]), int(pos[1] + y_off))

        if borde:
            sombra = fuente.render(linea, True, NEGRO)
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                surf.blit(sombra, rect.move(dx, dy))

        surf.blit(render, rect)
        y_off += salto

def dibujar_fondo_grid(screen, juego, ox, oy):
    """Dibuja el fondo cuadriculado del escenario."""
    screen.fill(NEGRO)
    pulso = int(16 * math.sin(juego["tiempo_global"] * (6.0 if juego["teto_enojada"] else 2.5)))
    base_r = 135 if juego["teto_enojada"] else ROJO_GRID[0]
    color_linea = (min(255, base_r + pulso), ROJO_GRID[1], ROJO_GRID[2])

    ancho_celda = ANCHO // 6
    alto_celda = 112
    for fila in range(2):
        for col in range(6):
            celda_rect = pygame.Rect(int(col * ancho_celda + ox), int(fila * alto_celda + oy), ancho_celda, alto_celda)
            if (fila + col) % 2 == 0:
                pygame.draw.rect(screen, (22, 6, 12), celda_rect)
            pygame.draw.rect(screen, color_linea, celda_rect, 1)

def dibujar_corazon(screen, x, y, color=ROJO_TETO):
    """Dibuja el corazón del jugador usando figuras geométricas."""
    pygame.draw.circle(screen, color, (x - 3, y - 2), 4)
    pygame.draw.circle(screen, color, (x + 3, y - 2), 4)
    pygame.draw.rect(screen, color, (x - 6, y - 2, 12, 5))
    pygame.draw.rect(screen, color, (x - 4, y + 3, 8, 3))
    pygame.draw.rect(screen, color, (x - 2, y + 6, 4, 2))

def dibujar_nota(screen, x, y, color=BLANCO):
    """Dibuja una nota musical sencilla para los proyectiles."""
    ix, iy = int(x), int(y)
    pygame.draw.circle(screen, color, (ix - 2, iy + 3), 5)
    pygame.draw.line(screen, color, (ix + 2, iy + 3), (ix + 2, iy - 9), 2)
    pygame.draw.line(screen, color, (ix + 2, iy - 9), (ix + 8, iy - 6), 2)

def dibujar(screen, juego, fuentes):
    """Renderiza el HUD, los menús, la caja de combate y los proyectiles."""
    ox = random.uniform(-juego["sacudida"], juego["sacudida"]) if juego["sacudida"] > 0 else 0.0
    oy = random.uniform(-juego["sacudida"], juego["sacudida"]) if juego["sacudida"] > 0 else 0.0

    dibujar_fondo_grid(screen, juego, ox, oy)

    # Vida de Teto
    dibujar_texto(screen, fuentes, "KASANE TETO", (42 + ox, 14 + oy), BLANCO, 18)
    bx_hp, by_hp = int(205 + ox), int(16 + oy)
    pygame.draw.rect(screen, ROJO_OSCURO, (bx_hp, by_hp, 240, 16))
    w_hp = int(240 * (juego["teto_hp"] / juego["teto_hp_max"]))
    if w_hp > 0:
        pygame.draw.rect(screen, ROJO_TETO, (bx_hp, by_hp, w_hp, 16))
    pygame.draw.rect(screen, BLANCO, (bx_hp, by_hp, 240, 16), 2)
    dibujar_texto(screen, fuentes, f"{juego['teto_hp']} / {juego['teto_hp_max']} HP", (458 + ox, 14 + oy), ROSA_TETO, 18)

    # Silueta temporal de Teto (antes de cargar sprites)
    vel_rebote = 9.0 if juego["teto_enojada"] else 5.0
    rebote = math.sin(juego["tiempo_global"] * vel_rebote) * 3.5
    temblor = math.sin(juego["tiempo_global"] * 45.0) * 6.0 if juego["teto_golpe_anim"] > 0 else 0.0
    teto_x = int(ANCHO // 2 + ox + temblor)
    teto_y = int(126 + oy + rebote)
    pygame.draw.circle(screen, ROJO_TETO, (teto_x, teto_y), 46)
    pygame.draw.circle(screen, BLANCO, (teto_x, teto_y), 46, 3)
    dibujar_texto(screen, fuentes, "TETO", (teto_x, teto_y), BLANCO, 20, centrado=True)

    if juego["dano_timer"] > 0:
        dibujar_texto(
            screen,
            fuentes,
            juego["dano_flotante"],
            (ANCHO // 2 + 115 + ox, juego["dano_y"] + oy),
            juego["color_dano_flotante"],
            26,
            centrado=True,
            borde=True,
        )

    # Caja principal
    bx, by, bw, bh = juego["caja_actual"]
    rect_caja = pygame.Rect(int(bx + ox), int(by + oy), int(bw), int(bh))
    pygame.draw.rect(screen, NEGRO, rect_caja)
    pygame.draw.rect(screen, BLANCO, rect_caja, 4)

    if juego["estado"] in ("INTRO", "MENU", "REACCION", "VICTORIA", "DERROTA"):
        dibujar_texto(screen, fuentes, juego["texto_visible"], (bx + 20 + ox, by + 20 + oy), BLANCO, 19, ancho_max=bw - 40)
        if juego["estado"] == "INTRO":
            dibujar_texto(screen, fuentes, "[Pulsa Z o Enter]", (bx + bw - 185 + ox, by + bh - 30 + oy), ROSA_TETO, 16)

    elif juego["estado"] == "SUBMENU":
        if juego["submenu_tipo"] == "ELOGIAR":
            dibujar_texto(screen, fuentes, "Elige qué decirle a Teto:", (bx + 20 + ox, by + 12 + oy), ROSA_TETO, 16)
            for idx, c in enumerate(juego["cumplidos"]):
                ix = bx + 42 + (idx % 2) * 268 + ox
                iy = by + 40 + (idx // 2) * 32 + oy
                color = AMARILLO if idx == juego["submenu_sel"] else BLANCO
                dibujar_texto(screen, fuentes, f"* {c['nombre']}", (ix, iy), color, 16)
                if idx == juego["submenu_sel"]:
                    dibujar_corazon(screen, int(ix - 15), int(iy + 8), ROJO_TETO)

        elif juego["submenu_tipo"] == "OBJETO":
            for idx, it in enumerate(juego["objetos"]):
                ix = bx + 48 + ox
                iy = by + 24 + idx * 52 + oy
                etiqueta = f"* {it['nombre']} (x{it['usos']}) - {it['desc']}"
                color = AMARILLO if idx == juego["submenu_sel"] else BLANCO
                dibujar_texto(screen, fuentes, etiqueta, (ix, iy), color, 17)
                if idx == juego["submenu_sel"]:
                    dibujar_corazon(screen, int(ix - 18), int(iy + 9), ROJO_TETO)

    elif juego["estado"] == "ESQUIVAR":
        screen.set_clip(rect_caja.inflate(-6, -6))
        for nota in juego["notas"]:
            dibujar_nota(screen, nota["x"] + ox, nota["y"] + oy, nota["color"])

        if juego["invuln"] <= 0 or int(juego["tiempo_global"] * 18) % 2 == 0:
            dibujar_corazon(screen, int(juego["alma_x"] + ox), int(juego["alma_y"] + oy), ROJO_TETO)
        screen.set_clip(None)

    # HUD del jugador
    hud_y = 398 + oy
    dibujar_texto(screen, fuentes, f"{juego['nombre_jugador']}  LV 1", (42 + ox, hud_y), BLANCO, 18)
    dibujar_texto(screen, fuentes, "HP", (220 + ox, hud_y), BLANCO, 18)

    hp_x = int(258 + ox)
    pygame.draw.rect(screen, ROJO_OSCURO, (hp_x, int(hud_y + 2), 110, 16))
    vida_w = int(110 * (juego["jugador_hp"] / juego["jugador_hp_max"]))
    if vida_w > 0:
        pygame.draw.rect(screen, AMARILLO, (hp_x, int(hud_y + 2), vida_w, 16))
    dibujar_texto(screen, fuentes, f"{juego['jugador_hp']} / {juego['jugador_hp_max']}", (382 + ox, hud_y), BLANCO, 18)

    # Botones
    btn_y = int(430 + oy)
    for i, nombre_btn in enumerate(juego["botones"]):
        bx_btn = int(40 + i * 200 + ox)
        activo = juego["estado"] == "MENU" and i == juego["boton_sel"]
        iluminar = juego["teto_hp"] <= 1 and nombre_btn == "PERDONAR"

        color_borde = AMARILLO if activo else ROJO_TETO
        color_texto = AMARILLO if (activo or iluminar) else ROJO_TETO

        rect_b = pygame.Rect(bx_btn, btn_y, 160, 36)
        pygame.draw.rect(screen, NEGRO, rect_b)
        pygame.draw.rect(screen, color_borde, rect_b, 3)

        if activo:
            dibujar_corazon(screen, bx_btn + 22, btn_y + 18, ROJO_TETO)
            txt_x = bx_btn + 40
        else:
            txt_x = bx_btn + 32

        dibujar_texto(screen, fuentes, nombre_btn, (txt_x, btn_y + 9), color_texto, 17)

def main():
    """Coordina la configuración en consola, el bucle de pygame y el reinicio."""
    mostrar_reglas()
    jugar_otra_vez = True

    while jugar_otra_vez:
        nombre, dificultad = pedir_configuracion()
        print("\nIniciando ventana del combate...")

        pygame.init()
        screen = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Batalla contra Kasane Teto")
        clock = pygame.time.Clock()

        fuentes = {}
        juego = crear_estado_juego(nombre, dificultad)

        while juego["corriendo"]:
            dt = min(clock.tick(60) / 1000.0, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    juego["corriendo"] = False
                elif event.type == pygame.KEYDOWN:
                    manejar_tecla(juego, event.key)

            actualizar(juego, dt)
            dibujar(screen, juego, fuentes)
            pygame.display.flip()

        pygame.quit()

        print("\n" + "-" * 45)
        if juego["estado"] == "VICTORIA":
            print(f"¡VICTORIA, {nombre}! Hiciste las paces con Teto en {juego['turno']} turnos.")
        elif juego["estado"] == "DERROTA":
            print(f"DERROTA, {nombre}. Aguantaste {juego['turno']} turnos contra Teto.")
        else:
            print("Partida cerrada antes de terminar.")
        print("-" * 45)

        jugar_otra_vez = preguntar_reintento()

    print("\n¡Gracias por jugar Batalla contra Kasane Teto!")
    sys.exit()

if __name__ == "__main__":
    main()