
import re
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# CONFIGURACIÓN DE CARPETAS
# --------------------------------------------------

carpeta = Path(
    r"C:\Users\marti\OneDrive\Documentos\GitHub"
    r"\treball-final-fenomens\resultsSeq"
)

carpeta_salida = Path(
    r"C:\Users\marti\OneDrive\Documentos\GitHub"
    r"\treball-final-fenomens\2.2"
)

carpeta_salida.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# BUSCAR ARCHIVOS .SEQ
# --------------------------------------------------

archivos = sorted(carpeta.glob("*.seq"))

if not archivos:
    print("No se han encontrado archivos .seq")
    exit()

# Agrupar simulaciones por dimensión
grupos = {}

# --------------------------------------------------
# LEER ARCHIVOS
# --------------------------------------------------

for archivo in archivos:

    # Extraer dimensión y temperatura
    coincidencia = re.search(
        r"L(\d+)-TEMP([0-9.]+)",
        archivo.name
    )

    if not coincidencia:
        print(f"Nombre no reconocido: {archivo.name}")
        continue

    L = int(coincidencia.group(1))
    T = float(coincidencia.group(2))

    # Leer datos
    datos = pd.read_csv(
        archivo,
        sep=r"\s+",
        header=None,
        comment="#",
        engine="python"
    )

    datos = datos.apply(pd.to_numeric, errors="coerce")
    datos = datos.dropna()

    if datos.shape[1] < 3:
        print(f"Archivo ignorado: {archivo.name}")
        continue

    # Columnas
    pasos = datos.iloc[:, 0]
    energia = datos.iloc[:, 1]
    magnetizacion = datos.iloc[:, 2]

    # Agrupar por dimensión
    if L not in grupos:
        grupos[L] = []

    grupos[L].append({
        "T": T,
        "pasos": pasos,
        "energia": energia,
        "magnetizacion": magnetizacion
    })

# --------------------------------------------------
# GENERAR UN PNG PARA CADA DIMENSIÓN
# --------------------------------------------------

for L, simulaciones in sorted(grupos.items()):

    fig, (ax1, ax2) = plt.subplots(
        2, 1,
        figsize=(12, 9)
    )

    # Ordenar temperaturas
    simulaciones.sort(key=lambda x: x["T"])

    for sim in simulaciones:

        T = sim["T"]
        etiqueta = f"T={T:.3f}"

        # Energía
        ax1.plot(
            sim["pasos"],
            sim["energia"],
            linewidth=0.9,
            label=etiqueta
        )

        # Magnetización
        ax2.plot(
            sim["pasos"],
            sim["magnetizacion"],
            linewidth=0.9,
            label=etiqueta
        )

    # Gráfico de energía
    ax1.set_title(f"Energía - Dimensión L={L}")
    ax1.set_xlabel("Pasos de Monte Carlo")
    ax1.set_ylabel("Energía")
    ax1.grid(True, alpha=0.3)
    ax1.legend(title="Temperatura", fontsize=8)

    # Gráfico de magnetización
    ax2.set_title(f"Magnetización - Dimensión L={L}")
    ax2.set_xlabel("Pasos de Monte Carlo")
    ax2.set_ylabel("Magnetización")
    ax2.grid(True, alpha=0.3)
    ax2.legend(title="Temperatura", fontsize=8)

    plt.tight_layout()

    # Guardar PNG
    salida = carpeta_salida / f"evolucion_L{L}.png"

    plt.savefig(
        salida,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Generado: {salida.name}")

# --------------------------------------------------
# FINALIZACIÓN
# --------------------------------------------------

print("\nTodos los gráficos han sido generados.")
print(f"Carpeta de salida: {carpeta_salida}")
