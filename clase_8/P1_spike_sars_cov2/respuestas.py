# -*- coding: utf-8 -*-

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ------------------------------------------------------------------
# Cargar datos
# ------------------------------------------------------------------

df = pd.read_csv("datos/dms_rbd_efectos.csv")

print("Filas originales:", len(df))

# ------------------------------------------------------------------
# 1. Descartar filas que no sean mutaciones
# ------------------------------------------------------------------

# Eliminamos casos donde el aminoácido mutante es igual al WT
df_mut = df[df["wildtype"] != df["mutation"]].copy()

print("Filas luego de descartar no-mutaciones:", len(df_mut))

# Contar faltantes por condición
faltantes = (
    df_mut
    .groupby("condition")["mut_delta_effect"]
    .apply(lambda x: x.isna().sum())
)

print("\nValores faltantes por condición:")
print(faltantes)

# ------------------------------------------------------------------
# 2. Heatmap aminoácido × posición para ACE2-binding
# ------------------------------------------------------------------

binding = df_mut[
    df_mut["condition"] == "ACE2-binding"
].copy()

heatmap_df = binding.pivot_table(
    index="mutation",
    columns="label_site",
    values="mut_delta_effect"
)

plt.figure(figsize=(18, 5))

sns.heatmap(
    heatmap_df,
    cmap="coolwarm",
    center=0,
    cbar_kws={"label": "Efecto sobre unión ACE2"}
)

plt.title("Efecto de mutaciones del RBD sobre unión a ACE2")
plt.xlabel("Posición")
plt.ylabel("Aminoácido mutante")

plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 3. Efecto promedio por posición
# ------------------------------------------------------------------

promedios = (
    df_mut
    .groupby(["label_site", "condition"])["mut_delta_effect"]
    .mean()
    .reset_index()
)

promedios_wide = promedios.pivot(
    index="label_site",
    columns="condition",
    values="mut_delta_effect"
)

plt.figure(figsize=(8, 6))

plt.scatter(
    promedios_wide["expression"],
    promedios_wide["ACE2-binding"],
    alpha=0.7
)

for sitio in [489, 502, 505]:
    if sitio in promedios_wide.index:

        x = promedios_wide.loc[sitio, "expression"]
        y = promedios_wide.loc[sitio, "ACE2-binding"]

        plt.scatter(
            x,
            y,
            color="red",
            s=80
        )

        plt.text(
            x,
            y,
            str(sitio)
        )

plt.axhline(0, color="gray", ls="--")
plt.axvline(0, color="gray", ls="--")

plt.xlabel("Efecto promedio sobre expresión")
plt.ylabel("Efecto promedio sobre unión ACE2")

plt.title("Promedio de efectos por posición")

plt.tight_layout()
plt.show()

# ------------------------------------------------------------------
# 4. Contar mutaciones que mejoran ACE2 más de 0.1
# ------------------------------------------------------------------

mutaciones_beneficiosas = binding[
    binding["mut_delta_effect"] > 0.1
]

conteos = (
    mutaciones_beneficiosas
    .groupby("label_site")
    .size()
    .sort_values(ascending=False)
)

print("\nPosiciones con más mutaciones beneficiosas:")
print(conteos.head(10))

# ------------------------------------------------------------------
# Verificar afirmación 1
# ------------------------------------------------------------------

top3 = conteos.head(3)

print("\nTop 3 posiciones:")
print(top3)

# ------------------------------------------------------------------
# Buscar N501Y
# ------------------------------------------------------------------

n501y = binding[
    (binding["label_site"] == 501)
    & (binding["wildtype"] == "N")
    & (binding["mutation"] == "Y")
]

print("\nMutación N501Y:")

if len(n501y) > 0:
    print(
        n501y[
            [
                "label_site",
                "wildtype",
                "mutation",
                "mut_delta_effect"
            ]
        ]
    )
else:
    print("N501Y no encontrada.")

# ------------------------------------------------------------------
# Verificar afirmación 2
# ------------------------------------------------------------------

print("\nEfectos promedio en posiciones 489, 502 y 505:")

print(
    promedios_wide.loc[
        [489, 502, 505],
        ["ACE2-binding", "expression"]
    ]
)