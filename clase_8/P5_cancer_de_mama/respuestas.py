# -*- coding: utf-8 -*-

# ============================================================
# P5 - ¿Se puede distinguir un tumor benigno de uno maligno?
# Curso de Python e IA en Ciencias Biológicas
# ============================================================

# 1. Importar bibliotecas
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# 2. Cargar los datos
# ============================================================

# Buscar el archivo dentro de la carpeta datos
archivo = "datos/wdbc.csv"

datos = pd.read_csv(archivo)

print("\n===== DESCRIPCIÓN DEL CONJUNTO DE DATOS =====")

print("Cantidad de muestras:", datos.shape[0])
print("Cantidad de columnas:", datos.shape[1])

print("\nCantidad de muestras por diagnóstico:")
print(datos["diagnostico"].value_counts())

print("\nPorcentaje de cada diagnóstico:")
print(datos["diagnostico"].value_counts(normalize=True) * 100)


# ============================================================
# 3. Graficar las distribuciones de las tres características
# ============================================================

caracteristicas = [
    "mean_texture",
    "worst_area",
    "worst_smoothness"
]

plt.figure(figsize=(15, 4))

for i, variable in enumerate(caracteristicas):

    plt.subplot(1, 3, i + 1)

    benignos = datos[datos["diagnostico"] == "benigno"][variable]
    malignos = datos[datos["diagnostico"] == "maligno"][variable]

    plt.hist(
        benignos,
        bins=20,
        alpha=0.6,
        label="Benigno",
        density=True
    )

    plt.hist(
        malignos,
        bins=20,
        alpha=0.6,
        label="Maligno",
        density=True
    )

    plt.xlabel(variable)
    plt.ylabel("Densidad")
    plt.title("Distribución de " + variable)
    plt.legend()

plt.tight_layout()

plt.savefig("distribuciones.png", dpi=300)
plt.show()

# ============================================================
# 3. Graficos de dispersión (usando 3 variables predictivas)
# ============================================================

# Visualización 3D interactiva de tumores

import pandas as pd
import plotly.express as px

# 3. Crear el gráfico 3D

figura = px.scatter_3d(
    datos,
    x="mean_texture",
    y="worst_area",
    z="worst_smoothness",
    color="diagnostico",

    color_discrete_map={
        "benigno": "royalblue",
        "maligno": "crimson"
    },

    hover_data=caracteristicas,

    opacity=0.7,

    title="Distribución 3D de tumores benignos y malignos",

    labels={
        "mean_texture": "Textura media",
        "worst_area": "Área peor",
        "worst_smoothness": "Suavidad peor",
        "diagnostico": "Diagnóstico"
    }
)


# 4. Personalizar la apariencia

figura.update_traces(
    marker=dict(size=4)
)

figura.update_layout(
    scene=dict(
        xaxis_title="Textura media",
        yaxis_title="Área peor",
        zaxis_title="Suavidad peor"
    ),

    legend_title="Diagnóstico",

    width=1000,
    height=750
)


# 5. Mostrar el gráfico interactivo

figura.show()


# 6. Guardar como archivo HTML

salida = "distribucion_3D_tumores.html"

figura.write_html(salida)

print("Gráfico guardado en:", salida)

# ============================================================
# 4. Graficos de dispersión (usando 3 variables al azar)
# ============================================================

import random

# 1. Seleccionar tres características al azar

caracteristicas_excluidas = [
    "mean_texture",
    "worst_area",
    "worst_smoothness"
]

caracteristicas_disponibles = [
    columna for columna in datos.columns
    if columna != "diagnostico"
    and columna not in caracteristicas_excluidas
]


caracteristicas = random.sample(caracteristicas_disponibles, 3)

print("Características seleccionadas:", caracteristicas)


# 2. Crear el gráfico 3D

figura = px.scatter_3d(
    datos,
    x=caracteristicas[0],
    y=caracteristicas[1],
    z=caracteristicas[2],
    color="diagnostico",

    color_discrete_map={
        "benigno": "royalblue",
        "maligno": "crimson"
    },

    hover_data=caracteristicas,

    opacity=0.7,

    title="Distribución 3D de tumores benignos y malignos",

    labels={
        caracteristicas[0]: caracteristicas[0],
        caracteristicas[1]: caracteristicas[1],
        caracteristicas[2]: caracteristicas[2],
        "diagnostico": "Diagnóstico"
    }
)


# 3. Personalizar la apariencia

figura.update_traces(
    marker=dict(size=4)
)

figura.update_layout(
    scene=dict(
        xaxis_title=caracteristicas[0],
        yaxis_title=caracteristicas[1],
        zaxis_title=caracteristicas[2]
    ),

    legend_title="Diagnóstico",

    width=1000,
    height=750
)


# 4. Mostrar el gráfico interactivo

figura.show()


# 5. Guardar como archivo HTML

salida = "distribucion_3D_aleatoria.html"

figura.write_html(salida)

print("Gráfico guardado en:", salida)
