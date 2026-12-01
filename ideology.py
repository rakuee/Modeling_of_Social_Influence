#!/usr/bin/env python3

# Posicion ideologica inicial de los agentes segun su edad.
#
# Lee data/ideology_by_age.csv (las lineas que empiezan con # se ignoran).
# Acepta dos formatos por linea:
#
#  a) Distribucion de encuesta (generada por build_ideology.py desde LAPOP):
#       edad_min,edad_max,p1,p2,...,p10
#     p_k = proporcion de personas que eligieron k en la escala 1-10.
#     Se sortea k con esas proporciones y luego un valor uniforme dentro
#     del intervalo [-1 + 0.2*(k-1), -1 + 0.2*k].
#
#  b) Normal (valores provisionales):
#       edad_min,edad_max,media,desv
#     Normal(media, desv) recortada al rango -1 a 1.

import random

IDEOLOGY_MIN = -1.0   # extrema izquierda
IDEOLOGY_MAX = 1.0    # extrema derecha
NSCALE = 10           # valores de la escala de la encuesta (1-10)


def scale_to_ideology(k):
    width = (IDEOLOGY_MAX - IDEOLOGY_MIN) / NSCALE
    low = IDEOLOGY_MIN + width * (k - 1)
    return random.uniform(low, low + width)


def pol1_to_interest(pol1):
    return (4 - pol1) / 3.0


class Ideology:

    def __init__(self, filename):
        self.groups = []   # lista de (edad_min, edad_max, valores)
        with open(filename) as fp:
            for line in fp:
                line = line.strip()
                if line == '' or line.startswith('#'):
                    continue
                row = line.split(',')
                values = [float(v) for v in row[2:]]
                if len(values) not in (2, NSCALE):
                    raise ValueError('Linea con formato desconocido: ' + line)
                self.groups.append((int(row[0]), int(row[1]), values))

    def get_group(self, age):
        for group in self.groups:
            if group[0] <= age <= group[1]:
                return group
        raise ValueError('No hay grupo de ideologia para la edad ' + str(age))

    def sample(self, age):
        edad_min, edad_max, values = self.get_group(age)
        if len(values) == NSCALE:
            # Distribucion de la encuesta: elegir k (1..10) y luego un punto
            # uniforme dentro de su intervalo en la escala -1 a 1
            k = random.choices(range(1, NSCALE + 1), weights=values)[0]
            return scale_to_ideology(k)
        media, desv = values
        x = random.gauss(media, desv)
        return min(max(x, IDEOLOGY_MIN), IDEOLOGY_MAX)


class Traits:
    """Rasgos politicos conjuntos por edad (data/traits_by_age.csv):
    ideologia, si es partidista y su interes en la politica.
    Se sortean juntos para conservar la relacion entre ellos."""

    def __init__(self, filename):
        self.groups = {}   # {(edad_min, edad_max): (celdas, pesos)}
        with open(filename) as fp:
            for line in fp:
                line = line.strip()
                if line == '' or line.startswith('#'):
                    continue
                row = line.split(',')
                key = (int(row[0]), int(row[1]))
                cell = (int(row[2]), int(row[3]), int(row[4]))   # l1n, partisan, pol1
                cells, weights = self.groups.setdefault(key, ([], []))
                cells.append(cell)
                weights.append(float(row[5]))

    def get_group(self, age):
        for (edad_min, edad_max), group in self.groups.items():
            if edad_min <= age <= edad_max:
                return group
        raise ValueError('No hay grupo de rasgos para la edad ' + str(age))

    def sample_traits(self, age):
        """Regresa (ideologia en -1..1, partidista 0/1, interes 0..1)."""
        cells, weights = self.get_group(age)
        l1n, partisan, pol1 = random.choices(cells, weights=weights)[0]
        return scale_to_ideology(l1n), partisan, pol1_to_interest(pol1)

    def sample(self, age):
        """Solo la ideologia (compatible con la clase Ideology)."""
        return self.sample_traits(age)[0]
