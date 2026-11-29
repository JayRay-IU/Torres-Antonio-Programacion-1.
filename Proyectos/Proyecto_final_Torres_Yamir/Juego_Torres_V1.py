"""
Nombre del juego: Batalla contra Kasane Teto
Integrante: José Antonio Yamir Torres Bermúdez - Licenciatura en Creatividad Digital
Fecha: Noviembre de 2026
Descripción: Juego de combate amistoso por turnos estilo RPG (Undertale) :D
"""

import math
import os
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

def dibujar_fondo_grid(screen, tiempo_global):
    """Dibuja el fondo cuadriculado del escenario."""
    screen.fill(NEGRO)
    pulso = int(16 * math.sin(tiempo_global * 2.5))
    color_linea = (min(255, ROJO_GRID[0] + pulso), ROJO_GRID[1], ROJO_GRID[2])

    ancho_celda = ANCHO // 6
    alto_celda = 112
    for fila in range(2):
        for col in range(6):
            celda_rect = pygame.Rect(col * ancho_celda, fila * alto_celda, ancho_celda, alto_celda)
            if (fila + col) % 2 == 0:
                pygame.draw.rect(screen, (22, 6, 12), celda_rect)
            pygame.draw.rect(screen, color_linea, celda_rect, 1)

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
        tiempo_global = 0.0
        corriendo = True

        while corriendo:
            dt = min(clock.tick(60) / 1000.0, 0.05)
            tiempo_global += dt

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    corriendo = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    corriendo = False

            dibujar_fondo_grid(screen, tiempo_global)
            dibujar_texto(
                screen,
                fuentes,
                f"BATALLA CONTRA KASANE TETO\nJugador: {nombre} | Dificultad: {dificultad}\n\n[Prototipo base - Pulsa ESC para salir]",
                (ANCHO // 2, ALTO // 2 - 40),
                BLANCO,
                19,
                centrado=True,
            )
            pygame.display.flip()

        pygame.quit()
        jugar_otra_vez = preguntar_reintento()

    print("\n¡Gracias por jugar Batalla contra Kasane Teto!")
    sys.exit()

if __name__ == "__main__":
    main()