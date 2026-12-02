"""
Nombre del juego: Batalla contra Kasane Teto
Integrante: José Antonio Yamir Torres Bermúdez - Licenciatura en Creatividad Digital
Fecha: Noviembre de 2026
Descripción: Juego de combate amistoso por turnos estilo RPG (Undertale) :D
(Fase 5: animaciones de sprites/GIFs, matriz de ataques, láseres y música de fondo)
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
    """Muestra el titulo y una mini guia rapida del jueguito :D"""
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
    """Pide el nombre del jugador y que eliga la dificultad en consola"""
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
    """Pregunta si quiere volver a jugar UvU"""
    while True:
        resp = input("\n¿Quieres volver a jugar? (S/N): ").strip().upper()
        if resp == "S":
            return True
        elif resp == "N":
            return False
        else:
            print("Opción no válida. Escribe 'S' para sí o 'N' para no.")

def obtener_fuente(fuentes, tam):
    """Obtiene o crea la fuente del tamaño que ocupemos"""
    if tam not in fuentes:
        fuentes[tam] = pygame.font.SysFont("consolas,couriernew,monospace", tam, bold=True)
    return fuentes[tam]

def buscar_archivo(nombres, clave, extensiones=(".gif", ".png", ".webp", ".jpg")):
    """Busca los sprites/gifs o musica en las carpetas del proyecto"""
    rutas = [
        BASE_DIR,
        os.path.join(BASE_DIR, "images"),
        os.path.join(BASE_DIR, "assets"),
        os.getcwd(),
    ]
    for carpeta in rutas:
        if not os.path.isdir(carpeta):
            continue
        for nombre in nombres:
            ruta = os.path.join(carpeta, nombre)
            if os.path.isfile(ruta):
                return ruta
        for archivo in os.listdir(carpeta):
            if clave in archivo.lower() and archivo.lower().endswith(extensiones):
                return os.path.join(carpeta, archivo)
    return None

def iniciar_musica():
    """Busca y pone la musica de fondo en bucle si encuentra el archivo"""
    extensiones_audio = (".mp3", ".ogg", ".wav")
    ruta = buscar_archivo(
        ["musica.mp3", "musica.ogg", "musica.wav", "teto.mp3", "teto.ogg", "teto.wav", "bgm.mp3", "bgm.ogg", "bgm.wav"],
        "musica",
        extensiones=extensiones_audio,
    )
    if not ruta:
        ruta = buscar_archivo([], "", extensiones=extensiones_audio)
    if ruta:
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(ruta)
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass

def ajustar_sprite(img, ancho, alto, quitar_negro=False):
    """Escala el sprite y le quita el fondo negro si hace falta"""
    img = pygame.transform.scale(img.convert_alpha(), (ancho, alto))
    if quitar_negro:
        for x in range(ancho):
            for y in range(alto):
                r, g, b, _ = img.get_at((x, y))
                if r < 25 and g < 25 and b < 25:
                    img.set_at((x, y), (0, 0, 0, 0))
    return img

def cargar_animacion(nombres, clave, ancho, alto, quitar_negro=False):
    """Carga los frames de un gif o una imagen fija"""
    ruta = buscar_archivo(nombres, clave)
    if not ruta:
        return []

    frames = []
    try:
        for surf, dur_ms in pygame.image.load_animation(ruta):
            s = ajustar_sprite(surf, ancho, alto, quitar_negro)
            dur = max(0.05, dur_ms / 1000.0) if dur_ms > 0 else 0.12
            frames.append((s, dur))
        if frames:
            return frames
    except Exception:
        pass

    try:
        img = pygame.image.load(ruta)
        frames.append((ajustar_sprite(img, ancho, alto, quitar_negro), 1.0))
    except pygame.error:
        pass

    return frames

def cargar_recursos():
    """Carga los sprites y arma el diccionario de fuentes"""
    return {
        "fuentes": {},
        "frames_teto": cargar_animacion(
            ["Teto.gif", "teto.gif", "Teto.png", "teto.png"],
            "teto",
            156,
            156,
        ),
        "frames_nota": cargar_animacion(
            ["Proyectiles_teto.gif", "proyectiles_teto.gif", "nota.gif", "nota.png"],
            "proyectil",
            28,
            28,
            quitar_negro=True,
        ),
    }

def dist_punto_segmento(px, py, x1, y1, x2, y2):
    """Calcula la distancia entre el alma y un láser"""
    dx = x2 - x1
    dy = y2 - y1
    largo2 = dx * dx + dy * dy
    if largo2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / largo2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

def avanzar_animacion(frames, idx, timer, dt):
    """Avanza los frames de las animaciones segun el tiempo"""
    if not frames:
        return 0, 0.0
    timer += dt
    _, dur_actual = frames[idx]
    if timer >= dur_actual:
        timer -= dur_actual
        idx = (idx + 1) % len(frames)
    return idx, timer

def crear_estado_juego(nombre_jugador, dificultad):
    """Arma el diccionario con todo el estado de la partida (los menus y todo lo demas)"""
    if dificultad == 1:
        mult_vel, dano_nota = 1.0, 5
    elif dificultad == 2:
        mult_vel, dano_nota = 1.25, 6
    else:
        mult_vel, dano_nota = 1.45, 8

    matriz_ataques = [
        [1, 0, 1, 0, 1],
        [0, 1, 0, 1, 0],
        [1, 1, 0, 1, 1],
        [0, 1, 1, 1, 0],
    ]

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
        "teto_frame_idx": 0,
        "teto_anim_timer": 0.0,
        "nota_frame_idx": 0,
        "nota_anim_timer": 0.0,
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
        "invuln": 0.0,
        "alma_x": 320.0,
        "alma_y": 310.0,
        "alma_vel": 200.0,
        "caja_actual": [40.0, 240.0, 560.0, 145.0],
        "caja_objetivo": [40.0, 240.0, 560.0, 145.0],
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
        "matriz_ataques": matriz_ataques,
        "oleada_idx": 0,
        "notas": [],
        "lasers": [],
        "trampa_activada": False,
        "tiempo_ataque": 0.0,
        "spawn_timer": 0.0,
        "patron_actual": 0,
    }

    poner_texto(
        juego,
        f"* ¡Hola {nombre_jugador}! ¡Soy Kasane Teto, la diva quimera!\n"
        "* ¡Veamos si puedes seguir el ritmo!",
    )
    return juego

def poner_texto(juego, mensaje):
    """Reinicia el texto para el efecto de maquina de escribir"""
    juego["texto_completo"] = mensaje
    juego["texto_visible"] = ""
    juego["indice_texto"] = 0.0

def iniciar_ataque(juego):
    """Prepara la cajita de combate y elige el patron de ataque de Teto"""
    juego["estado"] = "ESQUIVAR"
    juego["caja_objetivo"] = [215.0, 232.0, 210.0, 155.0]
    juego["alma_x"] = 320.0
    juego["alma_y"] = 310.0
    juego["notas"] = []
    juego["lasers"] = []
    juego["oleada_idx"] = 0

    if juego["trampa_activada"]:
        juego["patron_actual"] = "LASER"
        juego["tiempo_ataque"] = 7.5
        juego["spawn_timer"] = 0.2
        juego["trampa_activada"] = False
    else:
        juego["patron_actual"] = juego["turno"] % 2
        juego["tiempo_ataque"] = 6.2
        juego["spawn_timer"] = 0.25

def generar_ataques(juego, dt):
    """Genera las oleadas de notas con la matriz o los laseres si caiste en trampa"""
    juego["spawn_timer"] -= dt
    bx, by, bw, bh = juego["caja_objetivo"]
    cx, cy = juego["alma_x"], juego["alma_y"]

    if juego["patron_actual"] == "LASER":
        if juego["spawn_timer"] <= 0 and juego["tiempo_ataque"] > 1.4:
            juego["spawn_timer"] = 0.95
            lado = random.choice(["arriba", "abajo", "izq", "der"])
            if lado == "arriba":
                ox, oy = random.uniform(bx + 15, bx + bw - 15), by - 10
            elif lado == "abajo":
                ox, oy = random.uniform(bx + 15, bx + bw - 15), by + bh + 10
            elif lado == "izq":
                ox, oy = bx - 10, random.uniform(by + 15, by + bh - 15)
            else:
                ox, oy = bx + bw + 10, random.uniform(by + 15, by + bh - 15)

            juego["lasers"].append({
                "ox": ox,
                "oy": oy,
                "ang": math.atan2(cy - oy, cx - ox),
                "fase": "APUNTANDO",
                "timer": 0.0,
                "t_apuntar": 0.85,
                "t_fijar": 0.25,
                "t_disparar": 2.2,
            })
        return

    if juego["patron_actual"] == 0:
        if juego["spawn_timer"] <= 0:
            juego["spawn_timer"] = 1.15
            matriz = juego["matriz_ataques"]
            fila_objetivo = juego["oleada_idx"] % len(matriz)
            juego["oleada_idx"] += 1

            for f in range(len(matriz)):
                if f != fila_objetivo:
                    continue
                cols = len(matriz[f])
                paso_x = bw / (cols + 1)
                for c in range(cols):
                    if matriz[f][c] == 1:
                        juego["notas"].append({
                            "x": bx + paso_x * (c + 1),
                            "y": by - 12,
                            "vx": 0.0,
                            "vy": 125.0 * juego["mult_vel"],
                        })
    else:
        if juego["spawn_timer"] <= 0:
            juego["spawn_timer"] = 0.50
            lado = random.choice(["arriba", "izq", "der"])
            if lado == "arriba":
                nx, ny = random.uniform(bx, bx + bw), by - 14
            elif lado == "izq":
                nx, ny = bx - 14, random.uniform(by, by + bh)
            else:
                nx, ny = bx + bw + 14, random.uniform(by, by + bh)

            ang = math.atan2(cy - ny, cx - nx)
            vel = 135.0 * juego["mult_vel"]
            juego["notas"].append({
                "x": nx,
                "y": ny,
                "vx": math.cos(ang) * vel,
                "vy": math.sin(ang) * vel,
            })

def aplicar_dano_jugador(juego, cantidad):
    """Le baja vida al jugador, activa invulnerabilidad y checa si perdio"""
    if juego["invuln"] > 0:
        return False

    juego["jugador_hp"] = max(0, juego["jugador_hp"] - cantidad)
    juego["invuln"] = 1.0
    juego["sacudida"] = 7.5

    if juego["jugador_hp"] <= 0:
        juego["estado"] = "DERROTA"
        juego["caja_objetivo"] = [40.0, 240.0, 560.0, 145.0]
        if juego["teto_enojada"]:
            poner_texto(
                juego,
                "* Tu HP llegó a 0... ¡El ritmo de Teto fue demasiado fuerte!\n"
                "* Teto: '¡Hmph! ¡Te lo buscaste por insolente!'  [Pulsa Z/Enter]",
            )
        else:
            poner_texto(
                juego,
                "* Tu HP llegó a 0... ¡El ritmo de Teto fue demasiado fuerte!\n"
                "* Teto: '¡Hey, no te rindas tan rápido!'  [Pulsa Z/Enter]",
            )
        return True
    return False

def actualizar_esquivar(juego, dt):
    """Mueve el alma, actualiza los proyectiles y checa colisiones"""
    juego["tiempo_ataque"] -= dt
    generar_ataques(juego, dt)

    keys = pygame.key.get_pressed()
    dx = (1 if keys[pygame.K_RIGHT] or keys[pygame.K_d] else 0) - (1 if keys[pygame.K_LEFT] or keys[pygame.K_a] else 0)
    dy = (1 if keys[pygame.K_DOWN] or keys[pygame.K_s] else 0) - (1 if keys[pygame.K_UP] or keys[pygame.K_w] else 0)
    if dx != 0 and dy != 0:
        dx *= 0.707
        dy *= 0.707

    juego["alma_x"] += dx * juego["alma_vel"] * dt
    juego["alma_y"] += dy * juego["alma_vel"] * dt

    bx, by, bw, bh = juego["caja_objetivo"]
    juego["alma_x"] = max(bx + 14, min(bx + bw - 14, juego["alma_x"]))
    juego["alma_y"] = max(by + 14, min(by + bh - 14, juego["alma_y"]))

    for n in juego["notas"][:]:
        n["x"] += n["vx"] * dt
        n["y"] += n["vy"] * dt

        if math.hypot(n["x"] - juego["alma_x"], n["y"] - juego["alma_y"]) < 14:
            juego["notas"].remove(n)
            if aplicar_dano_jugador(juego, juego["dano_nota"]):
                return
            continue

        if n["x"] < bx - 40 or n["x"] > bx + bw + 40 or n["y"] < by - 40 or n["y"] > by + bh + 40:
            juego["notas"].remove(n)

    for lz in juego["lasers"][:]:
        lz["timer"] += dt
        if lz["fase"] == "APUNTANDO":
            lz["ang"] = math.atan2(juego["alma_y"] - lz["oy"], juego["alma_x"] - lz["ox"])
            if lz["timer"] >= lz["t_apuntar"]:
                lz["fase"] = "FIJADO"
                lz["timer"] = 0.0
        elif lz["fase"] == "FIJADO":
            if lz["timer"] >= lz["t_fijar"]:
                lz["fase"] = "DISPARANDO"
                lz["timer"] = 0.0
                juego["sacudida"] = max(juego["sacudida"], 3.5)
        elif lz["fase"] == "DISPARANDO":
            x1, y1 = lz["ox"], lz["oy"]
            x2 = x1 + math.cos(lz["ang"]) * 500.0
            y2 = y1 + math.sin(lz["ang"]) * 500.0
            if dist_punto_segmento(juego["alma_x"], juego["alma_y"], x1, y1, x2, y2) <= 9.0:
                if aplicar_dano_jugador(juego, juego["dano_nota"] + 2):
                    return
            if lz["timer"] >= lz["t_disparar"]:
                juego["lasers"].remove(lz)

    if juego["tiempo_ataque"] <= 0:
        juego["notas"].clear()
        juego["lasers"].clear()
        juego["turno"] += 1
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

def actualizar(juego, recursos, dt):
    """Actualiza animaciones, timers, la caja y la fase de esquivar"""
    juego["tiempo_global"] += dt

    juego["teto_frame_idx"], juego["teto_anim_timer"] = avanzar_animacion(
        recursos["frames_teto"], juego["teto_frame_idx"], juego["teto_anim_timer"], dt
    )
    juego["nota_frame_idx"], juego["nota_anim_timer"] = avanzar_animacion(
        recursos["frames_nota"], juego["nota_frame_idx"], juego["nota_anim_timer"], dt
    )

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
    """Maneja las teclas en los menus y dialogos"""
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
                    juego["trampa_activada"] = True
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
                    juego["trampa_activada"] = False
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
    """Dibuja texto en pantalla con salto de linea automatico"""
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
    """Dibuja el fondo cuadriculado del escenario"""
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
    """Dibuja el corazoncito del jugador"""
    pygame.draw.circle(screen, color, (x - 3, y - 2), 4)
    pygame.draw.circle(screen, color, (x + 3, y - 2), 4)
    pygame.draw.rect(screen, color, (x - 6, y - 2, 12, 5))
    pygame.draw.rect(screen, color, (x - 4, y + 3, 8, 3))
    pygame.draw.rect(screen, color, (x - 2, y + 6, 4, 2))

def dibujar(screen, juego, recursos):
    """Dibuja todo el escenario, HUD, sprites y ataques"""
    fuentes = recursos["fuentes"]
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

    # Sprite de Teto
    vel_rebote = 9.0 if juego["teto_enojada"] else 5.0
    rebote = math.sin(juego["tiempo_global"] * vel_rebote) * 3.5
    temblor = math.sin(juego["tiempo_global"] * 45.0) * 6.0 if juego["teto_golpe_anim"] > 0 else 0.0
    teto_x = int(ANCHO // 2 + ox + temblor)
    teto_y = int(126 + oy + rebote)

    if recursos["frames_teto"]:
        sprite = recursos["frames_teto"][juego["teto_frame_idx"]][0]
        screen.blit(sprite, sprite.get_rect(center=(teto_x, teto_y)))
    else:
        pygame.draw.circle(screen, ROJO_TETO, (teto_x, teto_y), 46)
        pygame.draw.circle(screen, BLANCO, (teto_x, teto_y), 46, 3)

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

        for n in juego["notas"]:
            nx, ny = int(n["x"] + ox), int(n["y"] + oy)
            if recursos["frames_nota"]:
                spr = recursos["frames_nota"][juego["nota_frame_idx"]][0]
                screen.blit(spr, spr.get_rect(center=(nx, ny)))
            else:
                pygame.draw.circle(screen, ROSA_TETO, (nx, ny), 7)
                pygame.draw.line(screen, BLANCO, (nx + 5, ny), (nx + 5, ny - 14), 2)
                pygame.draw.line(screen, BLANCO, (nx + 5, ny - 14), (nx + 11, ny - 11), 2)

        for lz in juego["lasers"]:
            x1, y1 = lz["ox"] + ox, lz["oy"] + oy
            x2 = x1 + math.cos(lz["ang"]) * 500.0
            y2 = y1 + math.sin(lz["ang"]) * 500.0
            if lz["fase"] == "APUNTANDO":
                pygame.draw.line(screen, NARANJA, (x1, y1), (x2, y2), 2)
            elif lz["fase"] == "FIJADO":
                col = BLANCO if int(lz["timer"] * 24) % 2 == 0 else AMARILLO
                pygame.draw.line(screen, col, (x1, y1), (x2, y2), 4)
            elif lz["fase"] == "DISPARANDO":
                pulso = int(math.sin(lz["timer"] * 30.0) * 2)
                pygame.draw.line(screen, ROJO_TETO, (x1, y1), (x2, y2), 14 + pulso)
                pygame.draw.line(screen, ROSA_TETO, (x1, y1), (x2, y2), 8)
                pygame.draw.line(screen, BLANCO, (x1, y1), (x2, y2), 4)

        if juego["invuln"] <= 0 or int(juego["invuln"] * 16) % 2 == 0:
            dibujar_corazon(screen, int(juego["alma_x"] + ox), int(juego["alma_y"] + oy), ROJO_TETO)

        screen.set_clip(None)

        for lz in juego["lasers"]:
            ex, ey = int(lz["ox"] + ox), int(lz["oy"] + oy)
            col_emisor = BLANCO if lz["fase"] == "DISPARANDO" else (AMARILLO if lz["fase"] == "FIJADO" else NARANJA)
            pygame.draw.circle(screen, col_emisor, (ex, ey), 6)
            pygame.draw.circle(screen, ROJO_TETO, (ex, ey), 6, 2)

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
    """Funcion principal que corre la consola, pygame y el reinicio :D"""
    mostrar_reglas()
    jugar_otra_vez = True

    while jugar_otra_vez:
        nombre, dificultad = pedir_configuracion()
        print("\nIniciando ventana del combate...")

        pygame.init()
        screen = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Batalla contra Kasane Teto")
        clock = pygame.time.Clock()

        iniciar_musica()
        recursos = cargar_recursos()
        juego = crear_estado_juego(nombre, dificultad)

        while juego["corriendo"]:
            dt = min(clock.tick(60) / 1000.0, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    juego["corriendo"] = False
                elif event.type == pygame.KEYDOWN:
                    manejar_tecla(juego, event.key)

            actualizar(juego, recursos, dt)
            dibujar(screen, juego, recursos)
            pygame.display.flip()

        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
        pygame.quit()

        print("\n" + "-" * 45)
        if juego["estado"] == "VICTORIA":
            print(f"¡VICTORIA, {nombre}! Hiciste las paces con Teto en {juego['turno']} turnos.")
        elif juego["estado"] == "DERROTA":
            print(f"DERROTA, {nombre}. Aguantaste {juego['turno']} turnos.")
        else:
            print("Partida cerrada antes de terminar.")
        print("-" * 45)

        jugar_otra_vez = preguntar_reintento()

    print("\n¡Gracias por jugar Batalla contra Kasane Teto!")
    sys.exit()

if __name__ == "__main__":
    main()