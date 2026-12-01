#!/usr/bin/env python3

# Analisis de sensibilidad de la tolerancia base eps0.
#
#   eps_i = eps0 * (1 - k1*|x_i|) * (1 - k2*partidista_i) * (1 - k3*interes_i)
#
# Se prueban varios valores de eps0 (k1, k2, k3 y mu quedan fijos con los
# valores de bounded_confidence.py). Para cada eps0 se corre la campana
# varias veces y se promedia el porcentaje de votos de cada candidato.
#
# Uso: ./sensitivity.py [PERSONAS] [DIAS] [REPETICIONES]
#      (por defecto 1000 personas, 90 dias, 20 repeticiones)
#
# Salidas:
#   resultados_sensibilidad.csv : eps0, votos promedio de cada candidato, ganador
#   sensitivity.png             : mapa de calor (x = eps0, y = candidatos)

import os
import sys

from population import Population
from ideology import Traits, Ideology
from bounded_confidence import (assign_epsilon, run_campaign, count_votes, CANDIDATES,
                                KAPPA_1, KAPPA_2, KAPPA_3, MU)
import build_ideology

EPS0_VALUES = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8]

POP_FILE = os.path.join('data', 'conjunto_datos_eic2025_105.csv')
OUT_CSV = 'resultados_sensibilidad.csv'
OUT_PNG = 'sensitivity.png'

COLORS = {'A': '#d62728', 'B': '#2ca02c', 'C': '#1f77b4'}
LABELS = {'A': 'izquierda', 'B': 'centro', 'C': 'derecha'}


def arg(position, default):
    return int(sys.argv[position]) if len(sys.argv) > position else default


def main():
    npeople = arg(1, 1000)
    ndays = arg(2, 90)
    reps = arg(3, 20)
    names = list(CANDIDATES)

    if os.path.exists(build_ideology.TRAITS_FILE):
        traits = Traits(build_ideology.TRAITS_FILE)
    else:
        print('#No se encontro', build_ideology.TRAITS_FILE, '- corre primero ./main.py')
        traits = Ideology(build_ideology.OUT_FILE)

    print('#Sensibilidad de eps0: personas=%d dias=%d repeticiones=%d' % (npeople, ndays, reps))
    print('#Fijos: k1=%.2f k2=%.2f k3=%.2f mu=%.2f' % (KAPPA_1, KAPPA_2, KAPPA_3, MU))
    print('#Candidatos:', CANDIDATES)

    # Una poblacion por repeticion. Antes de cada eps0 se regresa a la
    # ideologia inicial para que todos los eps0 partan del mismo punto.
    populations = []
    for r in range(reps):
        pop = Population(POP_FILE, npeople, ideology=traits).population
        populations.append((pop, [person.ideology for person in pop]))

    def average_votes():
        total = {c: 0.0 for c in names}
        for pop, x0 in populations:
            votes = count_votes(pop)
            for c in names:
                total[c] += 100.0 * votes[c] / npeople / reps
        return total

    def reset():
        for pop, x0 in populations:
            for person, x in zip(pop, x0):
                person.ideology = x

    day0 = average_votes()
    print('#Sin campana (dia 0): ' + '  '.join('%s %5.1f%%' % (c, day0[c]) for c in names))

    results = []   # lista de (eps0, {candidato: %})
    for eps0 in EPS0_VALUES:
        reset()
        for pop, x0 in populations:
            assign_epsilon(pop, eps0)          # k1, k2, k3 con sus valores fijos
            run_campaign(pop, ndays, mu=MU)
        share = average_votes()
        results.append((eps0, share))
        print('eps0=%.2f  ' % eps0 + '  '.join('%s %5.1f%%' % (c, share[c]) for c in names)
              + '   gana %s' % max(share, key=share.get))

    # Tabla CSV
    with open(OUT_CSV, 'w') as fp:
        fp.write('eps0,' + ','.join(names) + ',ganador\n')
        for eps0, share in results:
            fp.write('%.2f,' % eps0 + ','.join('%.2f' % share[c] for c in names)
                     + ',%s\n' % max(share, key=share.get))
    print('#Tabla guardada en', OUT_CSV)

    # Mapa de calor: x = eps0, y = candidatos, color = % de votos
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    grid = [[share[c] for eps0, share in results] for c in names]
    fig, ax = plt.subplots(figsize=(12, 3.8))
    fig.subplots_adjust(left=0.14, right=0.97, bottom=0.2, top=0.82)
    im = ax.imshow(grid, aspect='auto', cmap='viridis', vmin=0, vmax=100)
    for j, (eps0, share) in enumerate(results):
        winner = max(share, key=share.get)
        for i, c in enumerate(names):
            value = grid[i][j]
            ax.text(j, i, '%.0f' % value, ha='center', va='center', fontsize=10,
                    color='white' if value < 60 else 'black',
                    fontweight='bold' if c == winner else 'normal')
    ax.set_xticks(range(len(results)))
    ax.set_xticklabels(['%.2f' % eps0 for eps0, share in results])
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(['%s (%s)' % (c, LABELS.get(c, '')) for c in names])
    for label, c in zip(ax.get_yticklabels(), names):
        label.set_color(COLORS.get(c, 'black'))
    ax.set_xlabel('Tolerancia base  eps0')
    ax.set_title('Votos finales (%%) por candidato segun eps0 \n'
                 '%d personas, %d dias, promedio de %d repeticiones'
                 % (npeople, ndays, reps))
    fig.colorbar(im, ax=ax, label='Votos (%)', pad=0.01)
    plt.savefig(OUT_PNG)
    plt.close()
    print('#Grafica guardada en', OUT_PNG)


if __name__ == '__main__':
    main()
