#!/usr/bin/env python3

# Genera data/ideology_by_age.csv a partir de la encuesta LAPOP
# AmericasBarometer Mexico 2023 (data/MEX_2023_LAPOP_AmericasBarometer_v1.0_w.dta).
#
# Variables usadas:
#   l1n : escala izquierda/derecha, 1 (izquierda) a 10 (derecha)
#         ("No sabe" y "No responde" vienen como valores faltantes)
#   q2  : edad
#   wt  : peso de la muestra (factor de expansion)
#
# Para cada grupo de edad se guarda la proporcion (ponderada) de personas
# que eligieron cada valor 1..10 de la escala. Despues ideology.py sortea
# la ideologia de cada agente con esas proporciones.
#
# Tambien genera data/traits_by_age.csv: la tabla conjunta de
#   ideologia (l1n, 1-10) x partidista (vb10) x interes en la politica (pol1)
# por grupo de edad, para calcular el epsilon de cada persona.
#   vb10: 1 = se identifica con un partido, 2 = no
#   pol1: 1 = mucho, 2 = algo, 3 = poco, 4 = nada
#
# Uso: python3 build_ideology.py      (necesita pandas)

import os


DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
LAPOP_FILE = os.path.join(DATA_DIR, 'MEX_2023_LAPOP_AmericasBarometer_v1.0_w.dta')
OUT_FILE = os.path.join(DATA_DIR, 'ideology_by_age.csv')
TRAITS_FILE = os.path.join(DATA_DIR, 'traits_by_age.csv')

# Grupos de edad (el ultimo se cierra en 85, igual que population.py)
AGE_GROUPS = [(18, 29), (30, 44), (45, 59), (60, 85)]
SCALE = range(1, 11)


def age_group(df, edad_min, edad_max):
    """Filas del grupo de edad (el ultimo grupo incluye a los mayores de 85)."""
    if edad_max == AGE_GROUPS[-1][1]:
        return df[df.q2 >= edad_min]
    return df[(df.q2 >= edad_min) & (df.q2 <= edad_max)]


def main():
    import pandas as pd   # solo se necesita para leer el archivo de LAPOP
    full = pd.read_stata(LAPOP_FILE, convert_categoricals=False,
                         columns=['q2', 'l1n', 'vb10', 'pol1', 'wt'])
    total = len(full)
    df = full.dropna(subset=['l1n', 'q2'])
    print('Entrevistas: %d  con ideologia valida: %d' % (total, len(df)))

    lines = []
    lines.append('# Posicion ideologica por grupo de edad')
    lines.append('# Fuente: LAPOP AmericasBarometer Mexico 2023, variable l1n (1=izquierda, 10=derecha),')
    lines.append('# ponderada con wt. Generado por build_ideology.py; no editar a mano.')
    lines.append('#')
    lines.append('# Cada valor k de la escala 1-10 corresponde al intervalo')
    lines.append('# [-1 + 0.2*(k-1), -1 + 0.2*k] de la escala del modelo (-1 a 1).')
    lines.append('#')
    lines.append('# edad_min,edad_max,p1,p2,p3,p4,p5,p6,p7,p8,p9,p10')

    for edad_min, edad_max in AGE_GROUPS:
        g = age_group(df, edad_min, edad_max)
        weights = g.groupby('l1n')['wt'].sum()
        p = [weights.get(float(k), 0.0) / weights.sum() for k in SCALE]
        lines.append('%d,%d,' % (edad_min, edad_max) + ','.join('%.4f' % x for x in p))
        mean = sum(k * x for k, x in zip(SCALE, p))
        print('%d-%d: n=%d  media escala 1-10 = %.2f' % (edad_min, edad_max, len(g), mean))

    with open(OUT_FILE, 'w') as fp:
        fp.write('\n'.join(lines) + '\n')
    print('Guardado en', OUT_FILE)

    build_traits(full)


def build_traits(full):
    """Tabla conjunta ideologia x partidista x interes por grupo de edad."""
    df = full.dropna(subset=['l1n', 'q2', 'vb10', 'pol1'])
    print('Entrevistas con ideologia, partido e interes validos: %d' % len(df))

    lines = []
    lines.append('# Rasgos politicos por grupo de edad (tabla conjunta)')
    lines.append('# Fuente: LAPOP AmericasBarometer Mexico 2023, ponderada con wt.')
    lines.append('# Generado por build_ideology.py; no editar a mano.')
    lines.append('#')
    lines.append('# l1n:      ideologia 1 (izquierda) a 10 (derecha)')
    lines.append('# partisan: 1 = se identifica con un partido (vb10), 0 = no')
    lines.append('# pol1:     interes en la politica 1=mucho 2=algo 3=poco 4=nada')
    lines.append('# p:        proporcion de esa combinacion dentro del grupo de edad')
    lines.append('#')
    lines.append('# edad_min,edad_max,l1n,partisan,pol1,p')

    for edad_min, edad_max in AGE_GROUPS:
        g = age_group(df, edad_min, edad_max)
        weights = g.groupby(['l1n', 'vb10', 'pol1'])['wt'].sum()
        total = weights.sum()
        for (l1n, vb10, pol1), w in weights.items():
            partisan = 1 if int(vb10) == 1 else 0
            lines.append('%d,%d,%d,%d,%d,%.5f' % (edad_min, edad_max, int(l1n),
                                                  partisan, int(pol1), w / total))
        part = g[g.vb10 == 1]['wt'].sum() / g['wt'].sum()
        print('%d-%d: n=%d  partidistas=%.1f%%' % (edad_min, edad_max, len(g), 100 * part))

    with open(TRAITS_FILE, 'w') as fp:
        fp.write('\n'.join(lines) + '\n')
    print('Guardado en', TRAITS_FILE)


if __name__ == '__main__':
    main()
