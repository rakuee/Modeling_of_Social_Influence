#!/usr/bin/env python3

# by vdelaluz@enesmorelia.unam.mx
# Adaptado para leer la Encuesta Intercensal 2025 del INEGI
# (data/conjunto_datos_eic2025_105.csv).

from people import People
import csv
import random
import numpy as np

# Grupos de edad de la intercensal: (columna, edad_min, edad_max).
# Las columnas PCN_P_* son el porcentaje de la poblacion total en cada grupo.
# El grupo 75+ es abierto; aqui se cierra en 85 anios.
AGE_GROUPS = [
    ('PCN_P_15A19', 15, 19),
    ('PCN_P_20A24', 20, 24),
    ('PCN_P_25A29', 25, 29),
    ('PCN_P_30A34', 30, 34),
    ('PCN_P_35A39', 35, 39),
    ('PCN_P_40A44', 40, 44),
    ('PCN_P_45A49', 45, 49),
    ('PCN_P_50A54', 50, 54),
    ('PCN_P_55A59', 55, 59),
    ('PCN_P_60A64', 60, 64),
    ('PCN_P_65A69', 65, 69),
    ('PCN_P_70A74', 70, 74),
    ('PCN_P_75YMAS', 75, 85),
]

VOTING_AGE = 18


def read_inegi_row(filename, cvegeo):
    """Regresa la fila 'Valor' del lugar con clave CVEGEO
    (000000000 = total nacional, 160000000 = Michoacan, etc.)."""
    with open(filename, encoding='latin-1') as fp:
        for row in csv.DictReader(fp):
            if row['CVEGEO'] == cvegeo and row['ESTIMADOR'] == 'Valor':
                return row
    raise ValueError('No se encontro CVEGEO=' + cvegeo + ' en ' + filename)


class Population:

    def __init__(self, filename, npeople, cvegeo='000000000', ideology=None):
        
        self.population = []
        self.stat_population = {}   # {(edad_min, edad_max): porcentaje}

        row = read_inegi_row(filename, cvegeo)
        self.place = row['NOM_ENT'] + ' / ' + row['NOM_MUN'] + ' / ' + row['NOM_LOC']

        # Porcentaje de cada grupo, solo con edades de 18 anios o mas.
        # Del grupo 15-19 solo cuentan 18 y 19 (2 de 5 edades).
        groups = []
        weights = []
        for column, edad_min, edad_max in AGE_GROUPS:
            pct = float(row[column])
            first = max(edad_min, VOTING_AGE)
            if first > edad_max:
                continue
            pct = pct * (edad_max - first + 1) / (edad_max - edad_min + 1)
            groups.append((first, edad_max))
            weights.append(pct)
            self.stat_population[(first, edad_max)] = pct

        p = np.array(weights) / sum(weights)

        # Para cada persona: primero el grupo de edad (segun el INEGI),
        # luego una edad uniforme dentro del grupo.
        random.seed()
        choice = np.random.choice(len(groups), npeople, p=p)
        for j in range(npeople):
            edad_min, edad_max = groups[choice[j]]
            age = random.randint(edad_min, edad_max)
            if ideology is None:
                self.population.append(People(age, 'none'))
            elif hasattr(ideology, 'sample_traits'):
                # Traits: ideologia, partidista e interes sorteados juntos
                x, partisan, interest = ideology.sample_traits(age)
                self.population.append(People(age, 'none', x, partisan, interest))
            else:
                self.population.append(People(age, 'none', ideology.sample(age)))
