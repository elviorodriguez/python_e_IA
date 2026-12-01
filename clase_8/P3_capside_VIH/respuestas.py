# -*- coding: utf-8 -*-

from Bio.PDB import PDBParser, PPBuilder
import matplotlib.pyplot as plt
import numpy as np

# ==========================================
# Cargar estructura
# ==========================================

archivo_pdb = "datos/1A8O_coordenadas.pdb"

parser = PDBParser(QUIET=True)
estructura = parser.get_structure("VIH", archivo_pdb)

modelo = estructura[0]
cadena = modelo["A"]

# ==========================================
# Contar residuos y átomos
# ==========================================

residuos = []

for residuo in cadena:

    nombre = residuo.get_resname()

    # Ignorar aguas
    if nombre == "HOH":
        continue

    residuos.append(residuo)

n_residuos = len(residuos)

n_atomos = sum(len(r) for r in residuos)

print("Residuos:", n_residuos)
print("Átomos:", n_atomos)

# ==========================================
# Calcular phi y psi
# ==========================================

ppb = PPBuilder()

phis = []
psis = []

tabla_angulos = []

for pp in ppb.build_peptides(cadena):

    angulos = pp.get_phi_psi_list()

    for residuo, (phi, psi) in zip(pp, angulos):

        numero = residuo.id[1]
        nombre = residuo.get_resname()

        phi_deg = None
        psi_deg = None

        if phi is not None:
            phi_deg = np.degrees(phi)
            phis.append(phi_deg)

        if psi is not None:
            psi_deg = np.degrees(psi)
            psis.append(psi_deg)

        tabla_angulos.append(
            [numero, nombre, phi_deg, psi_deg]
        )

# ==========================================
# Mostrar tabla
# ==========================================

print("\nResiduo   Phi      Psi")

for fila in tabla_angulos:

    numero, nombre, phi, psi = fila

    print(
        f"{numero:4d}  {nombre:3s} "
        f"{str(round(phi,1)) if phi is not None else 'None':>8} "
        f"{str(round(psi,1)) if psi is not None else 'None':>8}"
    )

# ==========================================
# Diagrama de Ramachandran
# ==========================================

phi_plot = []
psi_plot = []

for fila in tabla_angulos:

    phi = fila[2]
    psi = fila[3]

    if phi is not None and psi is not None:

        phi_plot.append(phi)
        psi_plot.append(psi)

plt.figure(figsize=(7,7))

plt.scatter(
    phi_plot,
    psi_plot,
    color="steelblue",
    alpha=0.7
)

plt.xlim(-180,180)
plt.ylim(-180,180)

plt.xlabel("Phi (°)")
plt.ylabel("Psi (°)")
plt.title("Diagrama de Ramachandran")

plt.grid(True)

plt.show()

# ==========================================
# Identificación de hélices alfa
# ==========================================

helicoidales = []

for fila in tabla_angulos:

    numero, nombre, phi, psi = fila

    if phi is None or psi is None:
        continue

    es_helice = (
        -90 <= phi <= -30 and
        -80 <= psi <= 0
    )

    if es_helice:
        helicoidales.append(numero)

# ==========================================
# Buscar tramos consecutivos
# ==========================================

helices = []

if len(helicoidales) > 0:

    inicio = helicoidales[0]
    fin = helicoidales[0]

    for r in helicoidales[1:]:

        if r == fin + 1:

            fin = r

        else:

            if fin - inicio + 1 >= 4:
                helices.append((inicio, fin))

            inicio = r
            fin = r

    if fin - inicio + 1 >= 4:
        helices.append((inicio, fin))

# ==========================================
# Resultado final
# ==========================================

print("\nHélices alfa encontradas:\n")

for i, (inicio, fin) in enumerate(helices, start=1):

    print(
        f"H{i}: residuos {inicio}-{fin}"
    )

print("\nCantidad total de hélices:", len(helices))