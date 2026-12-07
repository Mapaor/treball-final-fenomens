

import numpy as np
import matplotlib.pyplot as plt
import os

# Ruta del archivo de datos
archivo = r"C:\Users\marti\OneDrive\Documentos\GitHub\treball-final-fenomens\2.3\medias.txt"

# Leer datos
datos = np.loadtxt(archivo)

# Extraer columnas
T = datos[:, 0]
energia = datos[:, 1]
magnetizacion = datos[:, 2]
Cv = datos[:, 3]
susceptibilidad = datos[:, 4]
dimension = datos[:, 5].astype(int)

# Obtener dimensiones diferentes
dimensiones = np.unique(dimension)

# Variables y títulos
variables = [
    (energia, "Energía media", r"$\langle E \rangle$"),
    (magnetizacion, "Magnetización absoluta media", r"$\langle |m| \rangle$"),
    (Cv, "Capacidad calorífica", r"$C_V$"),
    (susceptibilidad, "Susceptibilidad magnética", r"$\chi$")
]

# Crear figura con 2 filas y 3 columnas
fig, axes = plt.subplots(2, 3, figsize=(16, 9))

# Representar cada variable
for i, (variable, titulo, ylabel) in enumerate(variables):

    ax = axes.flat[i]

    for L in dimensiones:

        # Seleccionar datos de esa dimensión
        mascara = dimension == L

        temperaturas = T[mascara]
        valores = variable[mascara]

        # Ordenar por temperatura
        orden = np.argsort(temperaturas)

        temperaturas = temperaturas[orden]
        valores = valores[orden]

        # Dibujar curva
        ax.plot(
            temperaturas,
            valores,
            marker="o",
            linestyle="-",
            label=f"L = {L}"
        )

    ax.set_xlabel("Temperatura (T)")
    ax.set_ylabel(ylabel)
    ax.set_title(titulo)
    ax.legend(title="Dimensión")
    ax.grid(True, alpha=0.3)

# Ocultar los dos paneles sobrantes
axes.flat[4].axis("off")
axes.flat[5].axis("off")

# Ajustar distribución
plt.tight_layout()

# Guardar un único PNG en la carpeta 2.3
carpeta_salida = os.path.dirname(archivo)
ruta_png = os.path.join(carpeta_salida, "graficas.png")

plt.savefig(ruta_png, dpi=300, bbox_inches="tight")

plt.show()

print("\nGráfico guardado correctamente en:")
print(ruta_png)
