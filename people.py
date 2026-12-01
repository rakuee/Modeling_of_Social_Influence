#!/usr/bin/env python3

# by vdelaluz@enesmorelia.unam.mx

import random
from ideology import IDEOLOGY_MIN, IDEOLOGY_MAX

class People:
    age = 0
    religion = 'none'
    ideology = 0.0   # posicion ideologica x_i en escala -1 (izquierda) a 1 (derecha)
    partisan = 0     # 1 = se identifica con un partido, 0 = no
    interest = 0.0   # interes en la politica, 0 (nada) a 1 (mucho)
    epsilon = None   # umbral de tolerancia propio (None = usar el global)

    def __init__(self, age, religion, ideology=None, partisan=0, interest=0.0):
        self.age = age
        self.religion = religion
        # Si no se da ideologia, se asigna al azar (uniforme -1 a 1)
        if ideology is None:
            ideology = random.uniform(IDEOLOGY_MIN, IDEOLOGY_MAX)
        self.ideology = ideology
        self.partisan = partisan
        self.interest = interest
        self.epsilon = None

    # Regla de confianza acotada (Deffuant):
    # solo hay influencia si |x_i - x_j| < epsilon, y entonces
    # x_i(t+1) = x_i(t) + mu * w_ij * (x_j(t) - x_i(t))
    # Voto por cercania ideologica (Hotelling-Downs / Voronoi):
    # vota por el candidato cuya posicion esta mas cerca de su ideologia.
    # candidates = {'A': -0.6, 'B': 0.0, 'C': 0.6}
    def vote_ideology(self, candidates):
        return min(candidates, key=lambda c: abs(self.ideology - candidates[c]))

    def influence(self, other, epsilon, mu, w=1.0):
        if abs(self.ideology - other.ideology) < epsilon:
            self.ideology = self.ideology + mu * w * (other.ideology - self.ideology)
            return True
        return False

    #               x
    #!-----!----------------!-------------!
    #0 A  rp[0]    B   rp[0]+rp[1]  C    1.0
    def vote(self, rp):
        x = random.random()
        if (x < rp[0]):
            return 'A'
        elif ((x >= rp[0]) and (x < (rp[0]+rp[1]))):
            return 'B'
        else:
            return 'C'