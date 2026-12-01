#!/usr/bin/env python3

# by vdelaluz@enesmorelia.unam.mx


#people1 = People(18,'catolico')
#people2 = People(19,'musulman')
#people = [people1,people2]
#population_test = Population(people)

#from population import Population
#from probability_function import P_function
#from montecarlo import Montecarlo
#from bounded_confidence import run_campaign, EPSILON, MU
from bounded_confidence import test, EPSILON, MU, assign_epsilon, \
    EPSILON_0, KAPPA_1, KAPPA_2, KAPPA_3
import people
import sys

# ------------------------------------------------------------------
# DESACTIVADO TEMPORALMENTE: necesita los archivos del INEGI y de
# encuestas, que no estan en esta computadora.
# ------------------------------------------------------------------
#print('#Creating Population')
#mexico = Population('/home/vdelaluz/data/inegi2020/INEGI_exporta_11_1_2022_10_12_31.txt',200000)
#
## Dias de campana: segundo argumento opcional (por defecto 90)
#ndays = int(sys.argv[2]) if len(sys.argv) > 2 else 90
#print('#Running campaign: days='+str(ndays)+' epsilon='+str(EPSILON)+' mu='+str(MU))
#run_campaign(mexico.population, ndays)
#print('#Creating P_by_age Function')
#P_by_age = P_function('/home/vdelaluz/data/surveys/vote_by_age.csv',3)
#print('#Creating Montecarlo')
#ballot_2020_mx = Montecarlo(P_by_age,mexico.population)
#print('#Voting...')
#
##for person in mexico.population:
##    print(person.age)
#
#n = len(sys.argv)
#nrun = int(sys.argv[1])
#
#for i in range(nrun):
#    result_of_ballot = ballot_2020_mx.vote()
#    print(result_of_ballot['A'],result_of_ballot['B'],result_of_ballot['C'])

# ------------------------------------------------------------------
# SIMULACION COMPLETA EN UN SOLO COMANDO
#   1. Genera la ideologia y los rasgos politicos por edad desde LAPOP
#   2. Crea las personas con edades del INEGI (Intercensal 2025),
#      ideologia de -1 (izquierda) a 1 (derecha), si son partidistas
#      y su interes en la politica; calcula el epsilon de cada persona
#   3. Corre la campana (confianza acotada) y cuenta los votos
#   4. Guarda en resultados/ (se sobrescriben en cada ejecucion):
#        votos.dat     : votos por dia                     -> python3 plot_votes.py
#        ideologia.dat : ideologia de cada persona por dia -> ./animate.py
#
# Uso:  ./main.py                 (pregunta personas y dias)
#       ./main.py PERSONAS DIAS   (sin preguntas, p. ej. ./main.py 2000 90)
# ------------------------------------------------------------------
import os
from population import Population
from ideology import Ideology, Traits, IDEOLOGY_MIN, IDEOLOGY_MAX
import build_ideology

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
POP_FILE = os.path.join(DATA_DIR, 'conjunto_datos_eic2025_105.csv')
IDEOLOGY_FILE = build_ideology.OUT_FILE
TRAITS_FILE = build_ideology.TRAITS_FILE
CVEGEO = '000000000'   # 000000000 = total nacional


def ask_int(message, default):
    """Pide un entero positivo; si se presiona Enter usa el valor por defecto."""
    while True:
        text = input(message + ' [' + str(default) + ']: ').strip()
        if text == '':
            return default
        if text.isdigit() and int(text) > 0:
            return int(text)
        print('Escribe un numero entero mayor que 0.')


def arg_int(position, message, default):
    """Toma el valor de la linea de comandos; si no viene, lo pregunta."""
    if len(sys.argv) > position:
        text = sys.argv[position]
        if text.isdigit() and int(text) > 0:
            return int(text)
        print('#Valor invalido en la linea de comandos:', text)
    return ask_int(message, default)


NPEOPLE = arg_int(1, 'Numero de personas', 1000)
ndays = arg_int(2, 'Dias de campana', 90)

# 1. Ideologia por edad desde LAPOP
print('#Paso 1: ideologia por edad (LAPOP)')
if os.path.exists(build_ideology.LAPOP_FILE):
    try:
        build_ideology.main()
    except ImportError:
        print('#pandas no esta instalado: se usa el archivo existente', IDEOLOGY_FILE)
else:
    print('#No se encontro', build_ideology.LAPOP_FILE, '- se usa', IDEOLOGY_FILE)




# 2. Poblacion
print('#Paso 2: creando poblacion (INEGI EIC 2025)')
if os.path.exists(TRAITS_FILE):
    ideology = Traits(TRAITS_FILE)        # ideologia + partidista + interes
else:
    print('#No se encontro', TRAITS_FILE, '- solo ideologia')
    ideology = Ideology(IDEOLOGY_FILE)
mexico = Population(POP_FILE, NPEOPLE, CVEGEO, ideology)
ages = [person.age for person in mexico.population]
x = [person.ideology for person in mexico.population]
n = len(x)





# Epsilon de cada persona
assign_epsilon(mexico.population)
eps = [person.epsilon for person in mexico.population]
part = [person.epsilon for person in mexico.population if person.partisan == 1]
nopart = [person.epsilon for person in mexico.population if person.partisan == 0]



# 3. Campana y votos
print('#Paso 3: campana  days='+str(ndays)+' mu='+str(MU))

# Los resultados se guardan siempre en los mismos archivos (se sobrescriben).
# Para conservar una corrida, copia la carpeta resultados/ a otro lugar.

test(ndays=ndays, agents=mexico.population, plot_file=None,
     votes_file='resultados/votos.dat', ideology_file='resultados/ideologia.dat')
