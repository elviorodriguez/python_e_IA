
# ============================================================
# P4 - ¿Qué genes lleva un plásmido de la peste?
# Predicción de ORF en pPCP1
# ============================================================

# Importar bibliotecas
from Bio import SeqIO
from Bio.SeqUtils import gc_fraction
import pandas as pd
import matplotlib.pyplot as plt


# ------------------------------------------------------------
# 1. Parámetros
# ------------------------------------------------------------

archivo_fasta = "datos/pPCP1.fasta"

# Codones de inicio y terminación
codones_inicio = ["ATG", "GTG", "TTG"]
codones_stop = ["TAA", "TAG", "TGA"]

# Largo mínimo de los ORF (en aminoácidos)
largo_minimo = 100

# Código genético bacteriano
codigo_genetico = 11


# ------------------------------------------------------------
# 2. Leer el archivo FASTA
# ------------------------------------------------------------

registro = SeqIO.read(archivo_fasta, "fasta")

secuencia = registro.seq.upper()

largo_plasmido = len(secuencia)
porcentaje_gc = gc_fraction(secuencia) * 100

print("INFORMACIÓN DEL PLÁSMIDO")
print("------------------------")
print("Identificador:", registro.id)
print("Largo:", largo_plasmido, "pb")
print("Contenido G+C:", round(porcentaje_gc, 2), "%")


# ------------------------------------------------------------
# 3. Obtener las dos hebras
# ------------------------------------------------------------

# Hebra de referencia
hebra_positiva = secuencia

# Complementaria reversa
hebra_negativa = secuencia.reverse_complement()

hebras = {
    "+": hebra_positiva,
    "-": hebra_negativa
}


# ------------------------------------------------------------
# 4. Función para buscar ORF
# ------------------------------------------------------------

def buscar_orf(secuencia, hebra, offset):

    """
    Busca ORF en un marco de lectura.

    Un ORF:
    - Comienza con ATG, GTG o TTG.
    - Termina con TAA, TAG o TGA.
    - No contiene codones stop internos.

    Si hay varios codones de inicio antes del mismo stop,
    se selecciona el que genera el ORF más largo.

    Las posiciones se expresan sobre la secuencia original,
    usando coordenadas 1-based e incluyendo el stop.
    """

    orfs = []

    # Posiciones de los codones de inicio encontrados
    inicios = []

    # Recorrer la secuencia de tres en tres nucleótidos
    for posicion in range(offset, len(secuencia) - 2, 3):

        codon = str(secuencia[posicion:posicion + 3])

        # Si encontramos un codón de inicio
        if codon in codones_inicio:
            inicios.append(posicion)

        # Si encontramos un codón de terminación
        elif codon in codones_stop:

            # Si hay al menos un inicio previo
            if len(inicios) > 0:

                # Elegir el inicio más temprano:
                # genera el ORF más largo hasta este stop
                inicio = inicios[0]

                fin = posicion + 3

                # Extraer la secuencia del ORF
                secuencia_orf = secuencia[inicio:fin]

                # Traducir sin incluir el codón stop
                proteina = secuencia_orf[:-3].translate(
                    table=codigo_genetico
                )

                largo_aa = len(proteina)

                # Filtrar por largo mínimo
                if largo_aa >= largo_minimo:

                    # Convertir coordenadas a la hebra original
                    if hebra == "+":

                        inicio_original = inicio + 1
                        fin_original = fin

                    else:

                        inicio_original = largo_plasmido - fin + 1
                        fin_original = largo_plasmido - inicio

                    # Calcular marco de lectura
                    marco = offset + 1

                    if hebra == "-":
                        marco = -marco

                    orfs.append({
                        "Hebra": hebra,
                        "Marco": marco,
                        "Inicio": inicio_original,
                        "Fin": fin_original,
                        "Largo_nt": len(secuencia_orf),
                        "Largo_aa": largo_aa,
                        "Proteina": str(proteina)
                    })

            # Después de un stop comienza una nueva búsqueda
            inicios = []

    return orfs


# ------------------------------------------------------------
# 5. Buscar ORF en las seis posibilidades
# ------------------------------------------------------------

todos_los_orf = []

for nombre_hebra, sec in hebras.items():

    for marco in range(3):

        resultado = buscar_orf(
            sec,
            nombre_hebra,
            marco
        )

        todos_los_orf.extend(resultado)


# ------------------------------------------------------------
# 6. Crear una tabla de resultados
# ------------------------------------------------------------

tabla = pd.DataFrame(todos_los_orf)

# Ordenar por posición de inicio
tabla = tabla.sort_values("Inicio")

print("\nORF ENCONTRADOS")
print("----------------")

if len(tabla) > 0:

    print(tabla[
        ["Hebra", "Marco", "Inicio", "Fin",
         "Largo_nt", "Largo_aa"]
    ].to_string(index=False))

else:
    print("No se encontraron ORF con el largo mínimo establecido.")


# Guardar tabla en CSV
tabla.to_csv("CDS_encontradas.csv", index=False)

print("\nTabla guardada en CDS_encontradas.csv")


# ------------------------------------------------------------
# 7. Buscar los genes conocidos
# ------------------------------------------------------------

genes_conocidos = {
    "Pla": 312,
    "Pesticina": 357,
    "Proteina_inmunidad": 145
}

print("\nIDENTIFICACIÓN DE GENES CONOCIDOS")
print("---------------------------------")

for nombre, largo in genes_conocidos.items():

    coincidencias = tabla[tabla["Largo_aa"] == largo]

    print("\n", nombre, "-", largo, "aminoácidos")

    if len(coincidencias) > 0:

        print(coincidencias[
            ["Hebra", "Marco", "Inicio", "Fin", "Largo_aa"]
        ].to_string(index=False))

    else:

        print("No se encontró un ORF de ese largo exacto.")


# ------------------------------------------------------------
# 8. Graficar mapa lineal del plásmido
# ------------------------------------------------------------

fig, ax = plt.subplots(figsize=(14, 4))

# Dibujar el plásmido como una línea horizontal
ax.plot(
    [1, largo_plasmido],
    [0, 0],
    color="black",
    linewidth=2
)

for _, orf in tabla.iterrows():

    inicio = orf["Inicio"]
    fin = orf["Fin"]
    hebra = orf["Hebra"]

    # Coordenada central del ORF
    centro = (inicio + fin) / 2

    # Color según la hebra
    if hebra == "+":
        color = "green"
        direccion = 1
    else:
        color = "red"
        direccion = -1

    # Dibujar una flecha que representa el ORF
    ax.annotate(
        "",
        xy=(fin if hebra == "+" else inicio, direccion * 0.15),
        xytext=(inicio if hebra == "+" else fin, direccion * 0.15),
        arrowprops=dict(
            arrowstyle="->",
            color=color,
            linewidth=3
        )
    )

    # Etiquetar ORF con su largo en aminoácidos
    ax.text(
        centro,
        direccion * 0.25,
        str(orf["Largo_aa"]),
        ha="center",
        fontsize=8
    )


# Configurar el gráfico
ax.set_xlim(0, largo_plasmido)
ax.set_ylim(-0.6, 0.6)

ax.set_xlabel("Posición en el plásmido (pb)")
ax.set_title("Mapa de ORF predichos en pPCP1")

ax.set_yticks([])

ax.text(
    largo_plasmido * 0.98,
    0.45,
    "Verde: hebra + | Rojo: hebra -",
    ha="right",
    fontsize=9
)

plt.tight_layout()

plt.savefig("mapa_plasmido.png", dpi=300)

plt.show()

print("\nMapa guardado en mapa_plasmido.png")
