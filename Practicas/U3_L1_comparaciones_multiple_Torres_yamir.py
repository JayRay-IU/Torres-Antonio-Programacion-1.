# Lab U3 L1 Comparaciones Multiples
# Alumno: José Antonio Yamir Torres Bermúdez 
# Licenciatura: Creatividad Digital

# 01 - Ejercicio: Clasificacion por edad

edad = int(input("Ingresela edad de la persona: "))

if edad < 13:
    print("niño")
elif 13 <= edad <= 17:
    print("adolescente")
else:
    print("adulto")
    
# 02 - Ejercicio: alidar acceso (usuario y contraseña)

usuario_correcto = "TungTung67"
password_correcto = "BigBossGear"

usuario_ingresado = input("Ingrese su usuario: ")
password_ingresado = input("Ingrese su contraseña: ")

if usuario_ingresado == usuario_correcto and password_ingresado == password_correcto:
    print("Bienvenido de nuevo TungTung67!")
elif usuario_ingresado == usuario_correcto:
    print("la contraseña es incorrecta...")
else:
    print("usuario inexistente")
    
# 03 - Ejercicio : Calculadora de envío

peso = float(input("Ingrese el peso del paquete en kg: "))

if peso <= 7:
    costo = 32
elif peso <= 14:
    costo = 64
else:
    costo = 128
if peso > 10:
    costo * 0.90

print(f"El costo del envio es: ${costo:.2f}")

# 04 - Ejercicio : Clasificar la temperatura

temperatura = float(input("Ingrese la temperatura en grados: "))

if temperatura <= 16:
    print("La temperatura es fria")
elif temperatura <= 27:
    print("La temperatura es templada")
else:
    print("la temperatura es caliente")

# 05 - Ejercicio : Calificación con letras

calificacion = float(input("Ingrese una calificacion (0 - 100): "))

if calificacion <= 100:
    print("Su nota es S")
elif calificacion <= 90:
    print("Su nota es A")
elif calificacion <= 80:
    print("Su nota es B")
elif calificacion <= 70:
    print("Su nota es C")
elif calificacion <= 60:
    print("Su nota es D")
else:
    print("su nota es F")
    
# 06 - Ejercicio : Descuento por monto de compra

monto = float(input("Ingrese el monto de la compra: "))

if monto > 500:
    descuento_porcentaje = 20
elif monto > 200:
    descuento_porcentaje = 10
else:
    descuento_porcentaje = 0
    
monto_final = monto * (1 - descuento_porcentaje / 100)
    
# 07 Ejercicio : Solicitar el número al usuario
numero = float(input("Ingresa un número: "))

# Validacion usando comparacion encadenada
if 1 <= numero <= 100:
    print(f"El número {numero} está en el rango.")
else:
    print(f"El número {numero} NO está en el rango.")

#08 ejercicio: Clasificar el IMC

# Solicitar peso y estatura
peso = float(input("Ingresa tu peso en kg: "))
estatura = float(input("Ingresa tu estatura en metros: "))

# Calcular el IMC antes de clasificarlo
imc = peso / (estatura ** 2)

# Clasificación utilizando elif para las cuatro categorías
if imc < 18.5:
    clasificacion = "bajo peso"
elif 18.5 <= imc <= 24.9:
    clasificacion = "normal"
elif 25 <= imc <= 29.9:
    clasificacion = "sobrepeso"
else:
    clasificacion = "obesidad"

print(f"Tu IMC es {imc:.2f} y su clasificación es: '{clasificacion}'.")

#09 ejercicio: Tarifas de electricidad

# Solicitar el consumo mensual en kWh
consumo = float(input("Ingresa el consumo mensual en kWh: "))

# Identificar el tramo con elif y calcular el costo total
if consumo <= 150:
    costo_total = consumo * 1.20
elif consumo <= 300:
    costo_total = (150 * 1.20) + ((consumo - 150) * 1.80)
else:
    costo_total = (150 * 1.20) + (150 * 1.80) + ((consumo - 300) * 2.50)

# Imprimir el consumo y el costo total
print(f"Consumo: {consumo} kWh")
print(f"Costo total: ${costo_total}")








