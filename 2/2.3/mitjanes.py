
import numpy as np
import os

# Ruta fija de la carpeta
carpeta = r"C:\Users\marti\OneDrive\Documentos\GitHub\treball-final-fenomens\resultsSeq"

# Introducir datos
archivo = input("Introduce el nombre del archivo: ")
T = float(input("Introduce la temperatura: "))

# Construir ruta
ruta = os.path.join(carpeta, archivo)

# Leer datos
datos = np.loadtxt(ruta)

# Extraer columnas
primera_columna = datos[:, 0]
energia = datos[:, 1]
ultima_columna = datos[:, -1]
magnetizacion = datos[:, 2] / ultima_columna[0]
N = ultima_columna[0]

# Calcular energía media
energia_media = np.sum(energia) / primera_columna[-1]

# Calcular magnetización media
magnetizacion_media = np.sum(magnetizacion) / primera_columna[-1]

# Calcular media del cuadrado de la magnetización
magnetizacion_cuadrado_media = np.sum(magnetizacion**2) / primera_columna[-1]

# Constante de Boltzmann (unidades en las que kB = 1)
kB = 1.0

# Calcular susceptibilidad magnética
susceptibilidad = (N / (kB * T)) * (
    magnetizacion_cuadrado_media - magnetizacion_media**2
)

# Media del cuadrado de la energía
energia_cuadrado_media = np.sum(energia**2) / primera_columna[-1]

# Capacidad calorífica por espín
capacidad_calorifica = (
    energia_cuadrado_media - energia_media**2
) / (N * kB * T**2)

magnetizacion_media = np.sum(abs(magnetizacion)) / primera_columna[-1]


# Mostrar resultados
print("\n----- RESULTADOS -----")
print("Energía media:", energia_media)
print("Valor absoluto magnetización media:", magnetizacion_media)
print("Susceptibilidad magnética:", susceptibilidad)
print("Capacidad calorífica por espín:", capacidad_calorifica)