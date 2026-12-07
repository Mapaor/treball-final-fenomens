

import numpy as np
import os
import re

# Ruta de la carpeta de simulaciones
carpeta = r"C:\Users\marti\OneDrive\Documentos\GitHub\treball-final-fenomens\resultsSeq"

# Ruta del documento de resultados
archivo_salida = r"C:\Users\marti\OneDrive\Documentos\GitHub\treball-final-fenomens\2.3\medias.txt"

# Constante de Boltzmann
kB = 1.0

# Obtener todos los archivos .seq de la carpeta
archivos = sorted(
    archivo for archivo in os.listdir(carpeta)
    if archivo.lower().endswith(".seq")
)

# Comprobar que hay archivos
if not archivos:
    raise FileNotFoundError("No se han encontrado archivos .seq en la carpeta.")

print(f"\nSe han encontrado {len(archivos)} archivos .seq\n")

# Procesar cada archivo
for archivo in archivos:

    try:
        # Extraer dimensión del nombre del archivo
        coincidencia_dimension = re.search(r"L(\d+)", archivo)

        if coincidencia_dimension is None:
            print(f"Se omite {archivo}: no se encuentra la dimensión.")
            continue

        dimension = int(coincidencia_dimension.group(1))

        # Extraer temperatura del nombre del archivo
        coincidencia_temperatura = re.search(
            r"TEMP(-?\d+(?:\.\d+)?)", archivo
        )

        if coincidencia_temperatura is None:
            print(f"Se omite {archivo}: no se encuentra la temperatura.")
            continue

        T = float(coincidencia_temperatura.group(1))

        if T <= 0:
            print(f"Se omite {archivo}: temperatura no válida.")
            continue

        # Construir ruta
        ruta = os.path.join(carpeta, archivo)

        # Leer datos
        datos = np.loadtxt(ruta)

        if datos.ndim != 2 or datos.shape[1] < 3:
            print(f"Se omite {archivo}: formato de datos incorrecto.")
            continue

        # Extraer columnas
        primera_columna = datos[:, 0]
        energia = datos[:, 1]
        ultima_columna = datos[:, -1]

        magnetizacion = datos[:, 2] / ultima_columna[0]
        N = ultima_columna[0]

        # Número de medidas
        M = primera_columna[-1]

        if M <= 0 or N <= 0:
            print(f"Se omite {archivo}: número de medidas o N no válido.")
            continue

        # Energía media
        energia_media = np.sum(energia) / M

        # Magnetización media con signo
        magnetizacion_media = np.sum(magnetizacion) / M

        # Magnetización absoluta media
        magnetizacion_absoluta_media = (
            np.sum(np.abs(magnetizacion)) / M
        )

        # Media del cuadrado de la magnetización
        magnetizacion_cuadrado_media = (
            np.sum(magnetizacion**2) / M
        )

        # Susceptibilidad magnética
        susceptibilidad = (N / (kB * T)) * (
            magnetizacion_cuadrado_media - magnetizacion_media**2
        )

        # Media del cuadrado de la energía
        energia_cuadrado_media = np.sum(energia**2) / M

        # Capacidad calorífica por espín
        capacidad_calorifica = (
            energia_cuadrado_media - energia_media**2
        ) / (N * kB * T**2)

        # Guardar resultados
        with open(archivo_salida, "a") as f:
            f.write(
                f"{T:.6f} "
                f"{energia_media:.10f} "
                f"{magnetizacion_absoluta_media:.10f} "
                f"{capacidad_calorifica:.10f} "
                f"{susceptibilidad:.10f} "
                f"{dimension}\n"
            )

        print(f"Procesado: {archivo}")

    except Exception as error:
        print(f"Error al procesar {archivo}: {error}")

print("\n--------------------------------")
print("PROCESAMIENTO FINALIZADO")
print(f"Archivos encontrados: {len(archivos)}")
print(f"Resultados guardados en: {archivo_salida}")
print("--------------------------------")

