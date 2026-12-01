#!/usr/bin/env python3

# Grafica los votos por dia guardados por main.py en resultados/votos.dat
#
# Uso:
#   python3 plot_votes.py                          (grafica resultados/votos.dat)
#   python3 plot_votes.py otra_carpeta/votos.dat   (una copia que hayas guardado)
#   python3 plot_votes.py archivo1.dat archivo2.dat ...   (varias corridas juntas)
#
# La grafica se guarda junto al archivo con extension .png

import os
import sys


def read_votes(filename):
    """Lee un archivo de votos. Regresa (nombres, dias, votos, parametros)."""
    names = []
    days = []
    votes = {}
    params = []
    with open(filename) as fp:
        for line in fp:
            line = line.strip()
            if line.startswith('#dia'):
                names = line.split()[1:]
                votes = {c: [] for c in names}
            elif line.startswith('#'):
                params.append(line.lstrip('# '))
            elif line:
                row = line.split()
                days.append(int(row[0]))
                for c, v in zip(names, row[1:]):
                    votes[c].append(int(v))
    return names, days, votes, params


def main():
    files = sys.argv[1:] or ['resultados/votos.dat']
    for filename in files:
        if not os.path.exists(filename):
            print('No existe', filename, '- corre primero ./main.py')
            return

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    colors = {}
    for filename in files:
        names, days, votes, params = read_votes(filename)
        total = [sum(votes[c][i] for c in names) for i in range(len(days))]
        label_run = os.path.basename(filename) if len(files) > 1 else ''
        for c in names:
            pct = [100.0 * v / t for v, t in zip(votes[c], total)]
            line, = plt.plot(days, pct, color=colors.get(c),
                             label=('%s %s' % (c, label_run)).strip())
            colors.setdefault(c, line.get_color())
        print(filename)
        for p in params:
            print('  ', p)
        print('   dia 0:     ' + '  '.join('%s %.1f%%' % (c, 100.0 * votes[c][0] / total[0]) for c in names))
        print('   dia %d:    ' % days[-1] + '  '.join('%s %.1f%%' % (c, 100.0 * votes[c][-1] / total[-1]) for c in names))

    plt.xlabel('Dia de campana')
    plt.ylabel('Votos (%)')
    plt.title('Votos por candidato')
    plt.legend(fontsize=8)
    out = os.path.splitext(files[0])[0] + ('_comparacion' if len(files) > 1 else '') + '.png'
    plt.savefig(out)
    plt.close()
    print('Grafica guardada en', out)


if __name__ == '__main__':
    main()
