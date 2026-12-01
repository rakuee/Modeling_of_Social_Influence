#!/usr/bin/env python3

# Animaciones de la campana a partir de los archivos de resultados
# que guarda main.py:
#
#   resultados/votos.dat      votos por dia (#dia A B C)
#   resultados/ideologia.dat  ideologia de cada persona por dia
#
# Genera en la misma carpeta:
#   anim_grafica.gif  : votos por candidato dia a dia (lineas) y
#                       distribucion de la ideologia (histograma)
#   anim_personas.gif : cada persona es un circulo del color del
#                       candidato por el que votaria ese dia
#                       (necesita ideologia.dat)
#
# Uso:
#   ./animate.py                 (usa la carpeta resultados/)
#   ./animate.py otra_carpeta    (una copia de resultados/ que hayas guardado)

import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Patch

IDEOLOGY_MIN = -1.0
IDEOLOGY_MAX = 1.0


COLORS = {'A': '#d62728', 'B': '#2ca02c', 'C': '#1f77b4'}   # izquierda, centro, derecha
LABELS = {'A': 'izquierda', 'B': 'centro', 'C': 'derecha'}
FPS = 10


def read_header(filename):
    """Lee las lineas '# clave: valor' y la de parametros del encabezado."""
    info = {'params': ''}
    with open(filename) as fp:
        for line in fp:
            if not line.startswith('#'):
                break
            text = line.lstrip('# ').strip()
            if text.startswith('dia'):
                info['columns'] = text.split()[1:]
            elif text.startswith('eps0'):
                info['params'] = text
            elif ':' in text:
                key, value = text.split(':', 1)
                info[key.strip()] = value.strip()
    return info


def parse_candidates(text):
    """'A=-0.60 B=0.00 C=0.60' -> (['A','B','C'], array([-0.6, 0, 0.6]))"""
    names, positions = [], []
    for item in text.split():
        name, value = item.split('=')
        names.append(name)
        positions.append(float(value))
    return names, np.array(positions)


def read_votes(filename):
    """Votos por dia: regresa (nombres, matriz dias x candidatos)."""
    info = read_header(filename)
    data = np.loadtxt(filename, comments='#', ndmin=2)
    return info['columns'], data[:, 1:]


def read_ideologies(filename):
    """Ideologia por dia: matriz (dias x personas)."""
    data = np.loadtxt(filename, comments='#', ndmin=2)
    return data[:, 1:]


def votes_of(x, names, positions):
    """Indice del candidato mas cercano para cada ideologia."""
    return np.argmin(np.abs(x[:, None] - positions[None, :]), axis=1)


def candidate_zones(names, positions):
    """Limites de la zona de cada candidato (punto medio entre candidatos)."""
    order = np.argsort(positions)
    bounds = [IDEOLOGY_MIN] + [(positions[order[i]] + positions[order[i + 1]]) / 2
                               for i in range(len(order) - 1)] + [IDEOLOGY_MAX]
    return [(names[order[i]], bounds[i], bounds[i + 1]) for i in range(len(order))]


def animate_chart(pct, names, positions, out, subtitle, history=None):
    """pct: matriz (dias x candidatos) en %. history: ideologias (opcional);
    si no se da, solo se dibujan las lineas de votos."""
    ndays = len(pct) - 1
    days = np.arange(ndays + 1)

    if history is not None:
        bins = np.linspace(IDEOLOGY_MIN, IDEOLOGY_MAX, 41)
        ymax = max(np.histogram(h, bins=bins)[0].max() for h in history) * 1.1
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
        fig.subplots_adjust(top=0.82, wspace=0.25)
    else:
        fig, ax1 = plt.subplots(figsize=(7, 4.8))
        fig.subplots_adjust(top=0.82)

    # Lineas de votos
    lines = []
    for i, c in enumerate(names):
        line, = ax1.plot([], [], color=COLORS.get(c), lw=2.5,
                         label='%s (%s, x=%.1f)' % (c, LABELS.get(c, ''), positions[i]))
        lines.append(line)
    ax1.set_xlim(0, ndays)
    ax1.set_ylim(0, 100)
    ax1.set_xlabel('Dia de campana')
    ax1.set_ylabel('Votos (%)')
    ax1.set_title('Votos por candidato')
    ax1.legend(loc='upper left', fontsize=9)
    ax1.grid(alpha=0.3)
    texts = [ax1.text(0, 0, '', color=COLORS.get(c), fontsize=9, fontweight='bold')
             for c in names]

    # Histograma de ideologia con zonas de cada candidato
    bars = []
    if history is not None:
        for c, low, high in candidate_zones(names, positions):
            ax2.axvspan(low, high, color=COLORS.get(c), alpha=0.12)
        for i, c in enumerate(names):
            ax2.axvline(positions[i], color=COLORS.get(c), ls='--', lw=1.5)
            ax2.text(positions[i], ymax * 0.95, c, color=COLORS.get(c), ha='center',
                     fontweight='bold', fontsize=12)
        counts0 = np.histogram(history[0], bins=bins)[0]
        bars = ax2.bar(bins[:-1], counts0, width=bins[1] - bins[0], align='edge',
                       color='#555555', alpha=0.8)
        ax2.set_xlim(IDEOLOGY_MIN, IDEOLOGY_MAX)
        ax2.set_ylim(0, ymax)
        ax2.set_xlabel('Ideologia  (-1 izquierda, 1 derecha)')
        ax2.set_ylabel('Personas')
        ax2.set_title('Distribucion de la ideologia')

    title = fig.suptitle('')

    def update(d):
        for i, line in enumerate(lines):
            line.set_data(days[:d + 1], pct[:d + 1, i])
            texts[i].set_position((min(d + 1, ndays * 0.88), pct[d, i] + 1.5))
            texts[i].set_text('%.0f%%' % pct[d, i])
        if history is not None:
            counts = np.histogram(history[d], bins=bins)[0]
            for bar, h in zip(bars, counts):
                bar.set_height(h)
        title.set_text('Dia %d de %d\n%s' % (d, ndays, subtitle))
        return lines + list(bars) + texts + [title]

    frames = list(range(ndays + 1)) + [ndays] * FPS * 2   # pausa al final
    anim = FuncAnimation(fig, update, frames=frames, blit=False)
    anim.save(out, writer=PillowWriter(fps=FPS))
    plt.close(fig)


def animate_people(history, choice, names, positions, out, subtitle):
    ndays = len(history) - 1
    n = history.shape[1]

    # Cuadricula de circulos ordenada por la ideologia inicial:
    # izquierda a la izquierda, derecha a la derecha.
    cols = int(np.ceil(np.sqrt(n * 1.6)))
    rows = int(np.ceil(n / cols))
    order = np.argsort(history[0])
    gx = np.zeros(n)
    gy = np.zeros(n)
    for rank, person in enumerate(order):
        gx[person] = rank // rows
        gy[person] = rank % rows

    palette = np.array([matplotlib.colors.to_rgba(COLORS.get(c, '#999999')) for c in names])
    fig, ax = plt.subplots(figsize=(10, 6.8))
    # Tamano del circulo segun el espacio de la cuadricula (en puntos^2)
    cell = min(fig.get_figwidth() * 72 * 0.78 / (cols + 1),
               fig.get_figheight() * 72 * 0.72 / (rows + 1))
    size = (0.8 * cell) ** 2
    fig.subplots_adjust(top=0.84, bottom=0.12)
    scat = ax.scatter(gx, gy, s=size, c=palette[choice[0]], edgecolors='white', linewidths=0.5)
    ax.set_xlim(-1, cols)
    ax.set_ylim(-1, rows)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.annotate('', xy=(0.98, -0.04), xytext=(0.02, -0.04), xycoords='axes fraction',
                arrowprops=dict(arrowstyle='<->', color='#777777'))
    ax.text(0.02, -0.09, 'ideologia inicial: izquierda', transform=ax.transAxes,
            color='#777777', fontsize=9)
    ax.text(0.98, -0.09, 'derecha', transform=ax.transAxes, ha='right',
            color='#777777', fontsize=9)

    title = fig.suptitle('', fontsize=12)

    def legend_handles(d):
        return [Patch(color=COLORS.get(c), label='%s (%s): %d  (%.0f%%)'
                      % (c, LABELS.get(c, ''), np.sum(choice[d] == i),
                         100.0 * np.sum(choice[d] == i) / n))
                for i, c in enumerate(names)]

    legend = [ax.legend(handles=legend_handles(0), loc='upper center',
                        bbox_to_anchor=(0.5, 1.08), ncol=len(names), fontsize=10,
                        frameon=False)]

    def update(d):
        scat.set_facecolors(palette[choice[d]])
        changed = 0 if d == 0 else int(np.sum(choice[d] != choice[d - 1]))
        title.set_text('Dia %d de %d   -   %d personas cambiaron de candidato hoy\n%s'
                       % (d, ndays, changed, subtitle))
        legend[0].remove()
        legend[0] = ax.legend(handles=legend_handles(d), loc='upper center',
                              bbox_to_anchor=(0.5, 1.08), ncol=len(names),
                              fontsize=10, frameon=False)
        return [scat, title, legend[0]]

    frames = list(range(ndays + 1)) + [ndays] * FPS * 2   # pausa al final
    anim = FuncAnimation(fig, update, frames=frames, blit=False)
    anim.save(out, writer=PillowWriter(fps=FPS))
    plt.close(fig)


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else 'resultados'
    votes_file = os.path.join(folder, 'votos.dat')
    ideology_file = os.path.join(folder, 'ideologia.dat')
    if not os.path.exists(votes_file) and not os.path.exists(ideology_file):
        print('No hay resultados en', folder, '- corre primero ./main.py')
        return

    info = read_header(ideology_file if os.path.exists(ideology_file) else votes_file)
    names, positions = parse_candidates(info['candidatos'])
    subtitle = '%s personas' % info.get('personas', '?')

    if os.path.exists(ideology_file):
        history = read_ideologies(ideology_file)
        choice = np.array([votes_of(h, names, positions) for h in history])
        n = history.shape[1]
        pct = np.array([[100.0 * np.sum(ch == i) / n for i in range(len(names))]
                        for ch in choice])
    else:
        history = None
        columns, votes = read_votes(votes_file)
        pct = 100.0 * votes / votes.sum(axis=1, keepdims=True)

    out1 = os.path.join(folder, 'anim_grafica.gif')
    print('#Creando animacion de grafica...')
    animate_chart(pct, names, positions, out1, subtitle, history)
    print('#Guardada en', out1)

    if history is None:
        print('#No existe', ideology_file, '- no se puede hacer la animacion de personas')
        return
    out2 = os.path.join(folder, 'anim_personas.gif')
    print('#Creando animacion de personas...')
    animate_people(history, choice, names, positions, out2, subtitle)
    print('#Guardada en', out2)


if __name__ == '__main__':
    main()
