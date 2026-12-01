# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ==========================
# Cargar datos
# ==========================

counts = pd.read_csv(
    "conteos_genes.tsv",
    sep="\t",
    index_col=0
)

samples = pd.read_csv(
    "muestras.tsv",
    sep="\t"
)
 
# ==========================
# Filtrado
# ==========================

counts = counts[counts.mean(axis=1) >= 10]

# ==========================
# Normalización CPM
# ==========================

library_sizes = counts.sum(axis=0)

cpm = counts.divide(library_sizes, axis=1) * 1e6

# ==========================
# Muestras por condición
# ==========================

treated = samples.loc[
    samples["condition"] == "treated",
    "sample_name"
].tolist()

untreated = samples.loc[
    samples["condition"] == "untreated",
    "sample_name"
].tolist()

# ==========================
# Promedios
# ==========================

treated_mean = cpm[treated].mean(axis=1)
untreated_mean = cpm[untreated].mean(axis=1)

# pseudocount para evitar log(0)
log2fc = np.log2(
    (treated_mean + 1) /
    (untreated_mean + 1)
)

mean_expression = np.log2(
    (treated_mean + untreated_mean)/2 + 1
)

results = pd.DataFrame({
    "mean_expression": mean_expression,
    "log2FC": log2fc
})

# ==========================
# Top genes
# ==========================

top_repressed = results.sort_values(
    "log2FC"
).head(10)

top_induced = results.sort_values(
    "log2FC",
    ascending=False
).head(10)

top_repressed.to_csv(
    "top10_reprimidos.csv"
)

top_induced.to_csv(
    "top10_inducidos.csv"
)

print("\nTOP REPRIMIDOS")
print(top_repressed)

print("\nTOP INDUCIDOS")
print(top_induced)

# ==========================
# MA plot
# ==========================

plt.figure(figsize=(8,6))

plt.scatter(
    results["mean_expression"],
    results["log2FC"],
    s=8,
    alpha=0.5,
    color="gray"
)

gene_ps = "FBgn0261552"

plt.scatter(
    results.loc[gene_ps, "mean_expression"],
    results.loc[gene_ps, "log2FC"],
    color="red",
    s=60
)

plt.annotate(
    "ps",
    (
        results.loc[gene_ps, "mean_expression"],
        results.loc[gene_ps, "log2FC"]
    )
)

plt.axhline(
    0,
    color="black",
    linestyle="--"
)

plt.xlabel("Expresión media (log2 CPM)")
plt.ylabel("log2 Fold Change")
plt.title("RNAi contra pasilla")

plt.tight_layout()
plt.savefig("MA_plot.png", dpi=300)

plt.show()