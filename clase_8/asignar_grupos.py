# -*- coding: utf-8 -*-

import random
import time

problemas = {
    "P1": [],
    "P2": [],
    "P3": [],
    "P4": [],
    "P5": [],
    "P6": []
}

participantes = [
    "Alasia, Lucía",
    "Attala, Lucila",
    "Attala, Nicolás",
    "Bichara, Facundo",
    "Blancato, Victor Sebastian",
    "Bolatti, Elisa Maria",
    "Boselli, Victoria",
    "Buccolini, Lara",
    "Cerri, Agustina",
    "Chamorro, Nicolas",
    "Cogo Nic, Catalina",
    "Coux, Gabriela",
    "de Hernandez, Azul",
    "Di Domenica, Violeta",
    "Guastaferri, Florencia",
    "Merli, Marcelo Luciano",
    "Migueletti, Matias Renzo",
    "Morales, Enrique",
    "Pezzarini, Leonardo Simón",
    "Rodriguez, Eduardo Jose",
    "Serra, Esteban",
    "Suarez, Irina Paula",
    "Torres, Mercedes",
    "Vena, Rodrigo",
    "Vernetti, Cecilia",
]

# 1) Creamos un aleatorizador usando la entropía del sitema operativo
rng = random.SystemRandom()

# 2) Mezclamos los participantes y los grupos
participantes_mezclados = participantes.copy() 
rng.shuffle(participantes_mezclados)
grupos_mezclados = list(problemas.keys())
rng.shuffle(grupos_mezclados)

# 3) Repartimos "como cartas", uno a cada grupo, por turnos
for i, persona in enumerate(participantes_mezclados):
    grupo = grupos_mezclados[i % len(grupos_mezclados)]  # % = resto de la división
    problemas[grupo].append(persona)

# 4) Mostramos el resultado
print("\n" + "=" * 40)
print("ASIGNACIÓN DE GRUPOS")
print("=" * 40)
for grupo, integrantes in problemas.items():
    print(f"\n{grupo} ({len(integrantes)} personas):")
    for persona in sorted(integrantes):
        print(f"   - {persona}")
        time.sleep(1)