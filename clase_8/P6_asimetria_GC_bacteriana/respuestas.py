# -*- coding: utf-8 -*-
"""
P6 - ¿Dónde empieza a copiarse el cromosoma de una bacteria?
Solución de referencia (para el docente).

Uso:  python P6_solucion.py datos/REL606.gbk
"""

import numpy as np
import matplotlib.pyplot as plt
from Bio import SeqIO


def sesgo_por_ventana(secuencia, ventana):
    """Devuelve (inicios, sesgo) con el sesgo GC = (G-C)/(G+C) por ventana."""
    inicios, sesgos = [], []
    for i in range(0, len(secuencia) - ventana + 1, ventana):
        trozo = secuencia[i:i + ventana]
        g, c = trozo.count("G"), trozo.count("C")
        inicios.append(i)
        sesgos.append((g - c) / (g + c))
    return np.array(inicios), np.array(sesgos)


def es_adelantada(inicio, hebra, origen, terminador):
    """True si una CDS está en la hebra adelantada.

    El replicor que va del origen al terminador en el sentido de las
    posiciones crecientes tiene a la hebra + como adelantada. Como el
    cromosoma es circular, ese tramo puede pasar por la posición 0.
    """
    if origen < terminador:
        en_replicor_derecho = origen <= inicio < terminador
    else:
        en_replicor_derecho = inicio >= origen or inicio < terminador
    return hebra == 1 if en_replicor_derecho else hebra == -1


def main(archivo, ventana):
    # 1. Cargar y describir
    registro = SeqIO.read(archivo, "genbank")
    secuencia = str(registro.seq).upper()
    largo = len(secuencia)
    gc = (secuencia.count("G") + secuencia.count("C")) / largo
    cds = [f for f in registro.features if f.type == "CDS"]
    print(f"Largo: {largo:,} pb | G+C: {gc:.1%} | CDS: {len(cds)}")

    # 2. Sesgo por ventana
    inicios, sesgo = sesgo_por_ventana(secuencia, ventana)

    # 3. Suma acumulada: mínimo = origen, máximo = terminador
    acumulado = np.cumsum(sesgo)
    origen = int(inicios[acumulado.argmin()])
    terminador = int(inicios[acumulado.argmax()])
    print(f"Mínimo (origen):     {origen / 1e6:.3f} Mb")
    print(f"Máximo (terminador): {terminador / 1e6:.3f} Mb")

    # 4. Posición de dnaA
    dnaA = [f for f in cds if f.qualifiers.get("gene", [""])[0] == "dnaA"][0]
    pos_dnaA = int(dnaA.location.start)
    print(f"dnaA:                {pos_dnaA / 1e6:.3f} Mb")

    # 5. Hebra adelantada vs retrasada
    adelantadas = sum(es_adelantada(int(f.location.start), f.location.strand,
                                    origen, terminador) for f in cds)
    print(f"CDS en hebra adelantada: {adelantadas / len(cds):.1%}")

    # Gráficos
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(9, 6))
    x = inicios / 1e6
    ax1.bar(x, sesgo, width=ventana / 1e6,
            color=np.where(sesgo > 0, "tab:green", "tab:red"))
    ax1.axhline(0, color="k", linewidth=0.5)
    ax1.set_ylabel("Sesgo GC\n(G-C)/(G+C)")
    ax1.set_title(f"E. coli REL606 - ventanas de {ventana // 1000} kb")

    ax2.plot(x, acumulado, color="k")
    ax2.axvline(origen / 1e6, color="tab:blue", linestyle="--",
                label="mínimo (origen)")
    ax2.axvline(terminador / 1e6, color="tab:orange", linestyle="--",
                label="máximo (terminador)")
    ax2.axvline(pos_dnaA / 1e6, color="tab:purple", label="dnaA")
    ax2.set_xlabel("Posición en el cromosoma (Mb)")
    ax2.set_ylabel("Sesgo GC acumulado")
    ax2.legend()
    fig.tight_layout()
    fig.savefig("P6_sesgo_GC.png", dpi=150)
    plt.show()


genbank = "datos/REL606.gbk"
ventana = 10000
main(genbank, ventana)
