#!/usr/bin/env python3

# Regla de confianza acotada (Bounded Confidence) para la poblacion.
# Cada agente elige un contacto al azar de toda la poblacion (todavia no
# hay red social). Cada persona tiene su propio epsilon:
#
#   eps_i = eps0 * (1 - k1*|x_i|) * (1 - k2*partidista_i) * (1 - k3*interes_i)
#
#   |x_i|        : que tan extrema es su ideologia (0 centro, 1 extremo)
#   partidista_i : 1 si se identifica con un partido, 0 si no
#   interes_i    : interes en la politica, 0 (nada) a 1 (mucho)
#
# Si una persona no tiene epsilon propio se usa el global (EPSILON).

import random

EPSILON_0 = 0.4     # tolerancia base (escala -1 a 1)
KAPPA_1 = 0.5       # cuanto reduce la tolerancia ser extremo
KAPPA_2 = 0.5       # cuanto reduce la tolerancia ser partidista
KAPPA_3 = 0.3       # cuanto reduce la tolerancia el interes en la politica
EPSILON_MIN = 0.02  # nadie queda totalmente cerrado
EPSILON = EPSILON_0 # epsilon global para agentes sin epsilon propio
MU = 0.5            # tasa de convergencia, en (0, 1]


def compute_epsilon(person, eps0=EPSILON_0, k1=KAPPA_1, k2=KAPPA_2, k3=KAPPA_3):
    """Epsilon propio de una persona segun su extremismo, partido e interes."""
    eps = eps0 * (1 - k1 * abs(person.ideology)) \
               * (1 - k2 * person.partisan) \
               * (1 - k3 * person.interest)
    return max(eps, EPSILON_MIN)


def assign_epsilon(population, eps0=EPSILON_0, k1=KAPPA_1, k2=KAPPA_2, k3=KAPPA_3):
    """Calcula y guarda el epsilon de cada persona (con su ideologia inicial)."""
    for person in population:
        person.epsilon = compute_epsilon(person, eps0, k1, k2, k3)
    return population


def campaign_day(population, epsilon=EPSILON, mu=MU):
    """Un dia de campana: cada agente elige un contacto al azar y,
    si |x_i - x_j| < eps_i (la tolerancia de quien escucha), mueve su
    ideologia hacia la de el. Regresa cuantos agentes cambiaron."""
    changes = 0
    for person in population:
        other = random.choice(population)
        if other is person:
            continue
        eps = person.epsilon if person.epsilon is not None else epsilon
        if person.influence(other, eps, mu):
            changes = changes + 1
    return changes


def run_campaign(population, ndays, epsilon=EPSILON, mu=MU):
    """Repite campaign_day durante ndays dias."""
    for day in range(ndays):
        campaign_day(population, epsilon, mu)
    return population


CANDIDATES = {'A': -0.6, 'B': 0.0, 'C': 0.6}   # posicion ideologica de cada candidato (-1 a 1)


def count_votes(population, candidates=CANDIDATES):
    """Cada agente vota por el candidato mas cercano a su ideologia."""
    poll = {c: 0 for c in candidates}
    for person in population:
        poll[person.vote_ideology(candidates)] += 1
    return poll


def test(npeople=1000, ndays=90, plot_file='campaign_votes.png', agents=None,
         votes_file=None, ideology_file=None):
    """Muestra como cambian los votos por candidato durante la campana.
    Si no se da 'agents', usa agentes sinteticos (no necesita archivos).
    Si se da 'votes_file', guarda ahi la tabla '#dia A B C' para graficarla
    despues con plot_votes.py.
    Si se da 'ideology_file', guarda la ideologia de cada persona por dia
    (para las animaciones de animate.py)."""
    from people import People

    if agents is None:
        agents = [People(30, 'none') for i in range(npeople)]
    npeople = len(agents)
    names = list(CANDIDATES)

    print('#Candidatos (posicion ideologica):', CANDIDATES)
    print('#dia ' + ' '.join(names))
    history = []
    ideologies = []
    poll = count_votes(agents)
    history.append(poll)
    if ideology_file:
        ideologies.append([p.ideology for p in agents])
    print(0, ' '.join(str(poll[c]) for c in names))
    for day in range(1, ndays + 1):
        campaign_day(agents)
        poll = count_votes(agents)
        history.append(poll)
        if ideology_file:
            ideologies.append([p.ideology for p in agents])
        print(day, ' '.join(str(poll[c]) for c in names))

    # Resumen: antes vs despues de la campana
    first, last = history[0], history[-1]
    print('#Resultado'.ljust(16) + '  '.join('%8s' % c for c in names))
    print('#Antes (d0)'.ljust(16) + '  '.join('%7.1f%%' % (100.0 * first[c] / npeople) for c in names))
    print(('#Despues (d%d)' % ndays).ljust(16) + '  '.join('%7.1f%%' % (100.0 * last[c] / npeople) for c in names))
    print('#Ganador antes: %s   Ganador despues: %s'
          % (max(first, key=first.get), max(last, key=last.get)))

    # Grafica de la evolucion de votos por candidato
    if plot_file:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        days = range(len(history))
        for c in names:
            plt.plot(days, [100.0 * h[c] / npeople for h in history],
                     label='%s (x=%.1f)' % (c, CANDIDATES[c]))
        plt.xlabel('Dia de campana')
        plt.ylabel('Votos (%)')
        plt.title('Votos por candidato (eps0=%.2f, k=%.2f/%.2f/%.2f, mu=%.1f)'
                  % (EPSILON_0, KAPPA_1, KAPPA_2, KAPPA_3, MU))
        plt.legend()
        plt.savefig(plot_file)
        plt.close()
        print('#Grafica guardada en', plot_file)

    # Tabla de votos por dia en un archivo
    if votes_file:
        save_votes(votes_file, history, npeople, ndays)
        print('#Votos guardados en', votes_file)

    # Ideologia de cada persona por dia en un archivo
    if ideology_file:
        save_ideologies(ideology_file, ideologies, npeople, ndays)
        print('#Ideologia por persona guardada en', ideology_file)
    return history


def write_header(fp, npeople, ndays):
    """Encabezado comun de los archivos de resultados (lineas con #)."""
    import datetime
    names = list(CANDIDATES)
    fp.write('# fecha: %s\n' % datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    fp.write('# personas: %d\n' % npeople)
    fp.write('# dias: %d\n' % ndays)
    fp.write('# candidatos: %s\n'
             % ' '.join('%s=%.2f' % (c, CANDIDATES[c]) for c in names))
    fp.write('# eps0=%.2f k1=%.2f k2=%.2f k3=%.2f mu=%.2f\n'
             % (EPSILON_0, KAPPA_1, KAPPA_2, KAPPA_3, MU))


def make_folder(filename):
    import os
    folder = os.path.dirname(filename)
    if folder:
        os.makedirs(folder, exist_ok=True)


def save_ideologies(filename, ideologies, npeople, ndays):
    """Guarda una linea por dia: 'dia x_1 x_2 ... x_n' (ideologia -1 a 1)."""
    make_folder(filename)
    with open(filename, 'w') as fp:
        write_header(fp, npeople, ndays)
        fp.write('#dia ideologia_persona_1 ... ideologia_persona_%d\n' % npeople)
        for day, xs in enumerate(ideologies):
            fp.write('%d %s\n' % (day, ' '.join('%.4f' % x for x in xs)))


def save_votes(filename, history, npeople, ndays):
    """Guarda los votos por dia; las lineas con # son los parametros."""
    names = list(CANDIDATES)
    make_folder(filename)
    with open(filename, 'w') as fp:
        write_header(fp, npeople, ndays)
        fp.write('#dia ' + ' '.join(names) + '\n')
        for day, poll in enumerate(history):
            fp.write('%d %s\n' % (day, ' '.join(str(poll[c]) for c in names)))


if __name__ == '__main__':
    import sys
    ndays = int(sys.argv[1]) if len(sys.argv) > 1 else 90
    test(1000, ndays)
