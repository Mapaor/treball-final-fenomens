

import re
import os
import matplotlib.pyplot as plt
from collections import defaultdict

# =====================================================
# CONFIGURACIÓN
# =====================================================

archivo = "logIsingSeq.out"

carpeta_salida = (
    r"C:\Users\marti\OneDrive\Documentos\GitHub"
    r"\treball-final-fenomens\2.5"
)

archivo_salida = os.path.join(
    carpeta_salida, "CPUTIME_vs_L.png"
)

os.makedirs(carpeta_salida, exist_ok=True)

# =====================================================
# LECTURA DEL ARCHIVO
# =====================================================

with open(archivo, "r", encoding="utf-8") as f:
    contenido = f.read()

bloques = re.split(r"(?=L\s*=)", contenido)

datos = []

for bloque in bloques:

    match_L = re.search(r"L\s*=\s*(\d+)", bloque)
    match_MCTOT = re.search(r"MCTOT\s*=\s*(\d+)", bloque)
    match_CPU = re.search(r"CPUTIME\s*=\s*([-\d.Ee+]+)", bloque)

    pasos = re.findall(r"MC\s*=\s*(\d+)", bloque)

    if match_L and match_MCTOT and match_CPU and pasos:

        L = int(match_L.group(1))
        MCTOT = int(match_MCTOT.group(1))
        CPU = float(match_CPU.group(1))
        MC_final = int(pasos[-1])

        datos.append((L, MCTOT, CPU, MC_final))


# =====================================================
# AGRUPAR POR MCTOT Y L
# =====================================================

agrupados = defaultdict(list)

for L, MCTOT, CPU, MC in datos:
    agrupados[(MCTOT, L)].append((CPU, MC))


# =====================================================
# REPRESENTACIÓN GRÁFICA
# =====================================================

plt.figure(figsize=(10, 7))

valores_MCTOT = sorted(set(d[1] for d in datos))

for MCTOT in valores_MCTOT:

    Ls = []
    CPUs = []
    MCs = []

    dimensiones = sorted(
        L for m, L in agrupados if m == MCTOT
    )

    for L in dimensiones:

        simulaciones = agrupados[(MCTOT, L)]

        # Media de CPUTIME entre las distintas temperaturas
        CPU_medio = sum(s[0] for s in simulaciones) / len(simulaciones)

        # Último MC registrado
        MC_final = max(s[1] for s in simulaciones)

        Ls.append(L)
        CPUs.append(CPU_medio)
        MCs.append(MC_final)

    plt.plot(
        Ls,
        CPUs,
        marker="o",
        linewidth=2,
        markersize=6,
        label=f"MCTOT = {MCTOT}"
    )

    # Anotar el último MC de cada punto
    for L, CPU, MC in zip(Ls, CPUs, MCs):

        plt.annotate(
            f"{MC} MC",
            (L, CPU),
            textcoords="offset points",
            xytext=(5, 7),
            fontsize=8
        )


# =====================================================
# FORMATO Y GUARDADO
# =====================================================

plt.xlabel("Dimensión del sistema (L)", fontsize=12)
plt.ylabel("CPUTIME (s)", fontsize=12)

plt.title("CPUTIME en función de L para distintos MCTOT")

plt.xticks(sorted(set(d[0] for d in datos)))
plt.grid(True, alpha=0.3)
plt.legend(title="Número total de MC")

plt.tight_layout()
plt.savefig(archivo_salida, dpi=300)
plt.show()

print(f"Simulaciones procesadas: {len(datos)}")
print(f"Valores de MCTOT encontrados: {valores_MCTOT}")
print(f"Gráfico guardado en: {archivo_salida}")
