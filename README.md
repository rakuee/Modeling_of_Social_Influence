# Simulación de Elecciones Presidenciales en México

Modelo basado en agentes con **Monte Carlo** para estudiar cómo cambia la intención de voto durante una campaña cuando las personas se influyen entre sí según su **ideología**.

## Funcionamiento

- Se crea una población con las **edades** de la Encuesta Intercensal 2025 del INEGI.
- A cada persona se le asigna, según su edad, una **ideología** de izquierda (-1) a derecha (1), si **simpatiza con un partido** y su **interés en la política**. Estos datos vienen de la encuesta LAPOP México 2023.
- Cada persona tiene una **tolerancia**: solo escucha a quien piensa parecido. Los extremos, los partidistas y quienes tienen mucho interés en la política son menos tolerantes.
- Durante la **campaña**, cada día cada persona conversa con otra al azar. Si sus ideologías son cercanas, se acerca a la opinión del otro (regla de **confianza acotada**).
- Cada persona **vota** por el candidato más cercano a su ideología: **A** (izquierda), **B** (centro) o **C** (derecha).

Como las personas y las conversaciones se sortean al azar, cada ejecución es un escenario distinto (Monte Carlo).

## Ecuaciones implementadas

**1. Tolerancia de cada persona** (`bounded_confidence.py`)

$$\varepsilon_i = \max\Big(\varepsilon_0\,(1-\kappa_1|x_i|)\,(1-\kappa_2\,p_i)\,(1-\kappa_3\,I_i),\ \varepsilon_{min}\Big)$$

donde $x_i$ es la ideología (-1 a 1), $p_i$ vale 1 si es partidista y 0 si no, e $I_i$ es el interés en la política (0 a 1). Valores: $\varepsilon_0=0.4$, $\kappa_1=0.5$, $\kappa_2=0.5$, $\kappa_3=0.3$, $\varepsilon_{min}=0.02$.

**2. Regla de confianza acotada (Deffuant)** (`people.py`)

$$\text{si } |x_i - x_j| < \varepsilon_i: \quad x_i(t+1) = x_i(t) + \mu\,w_{ij}\,\big(x_j(t) - x_i(t)\big)$$

con $\mu = 0.5$ y $w_{ij} = 1$. El contacto $j$ se elige al azar.

**3. Voto por cercanía ideológica (Hotelling-Downs)** (`people.py`)

$$\text{voto}_i = \arg\min_{c} |x_i - x_c|, \qquad x_A=-0.6,\ x_B=0,\ x_C=0.6$$

**4. Escala LAPOP (1-10) a ideología** (`ideology.py`)

$$x_i \sim U\big[-1+0.2(k-1),\ -1+0.2k\big]$$

donde $k$ se sortea con las proporciones $p_k$ de la encuesta en el grupo de edad de la persona.

**5. Interés en la política** (`ideology.py`)

$$I_i = \frac{4 - \text{pol1}}{3}$$

donde pol1 va de 1 (mucho) a 4 (nada).

**6. Grupo de edad 15-19 ajustado a edad de votar** (`population.py`)

$$\text{pct}' = \text{pct}\cdot\frac{\text{edad}_{max} - 18 + 1}{\text{edad}_{max} - \text{edad}_{min} + 1}$$

Del grupo 15-19 solo cuentan las personas de 18 y 19 años.

## Instalación

Con Python 3 (Linux, macOS o WSL), instala los requerimientos en un entorno virtual:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Crea la carpeta `data/` y coloca ahí los datos, que no se incluyen en el repositorio:

- `conjunto_datos_eic2025_105.csv`: INEGI, Encuesta Intercensal 2025.
- `MEX_2023_LAPOP_AmericasBarometer_v1.0_w.dta`: [LAPOP México 2023](https://www.vanderbilt.edu/lapop/mexico.php).

Las tablas de ideología por edad se generan solas a partir del archivo de LAPOP al ejecutar `main.py`.

Para ejecutar:

```bash
python3 main.py 2000 90      # simulación: 2000 personas, 90 días
python3 plot_votes.py        # gráfica de votos
python3 animate.py           # animaciones
python3 sensitivity.py       # análisis de sensibilidad
```

Los resultados se guardan en la carpeta `resultados/`.

## Resultados

**Votos por día.** El centro (B) sube de 41 % a 52 % durante la campaña, mientras la izquierda (A) baja de 30 % a 18 %.

![Votos por candidato](imagenes/votos.png)

**Animación.** Cada círculo es una persona y su color es el candidato por el que votaría ese día (rojo A, verde B, azul C). Se ve cómo las personas cambian de candidato conforme avanza la campaña.

![Animación de las personas](imagenes/anim_personas.gif)

**Sensibilidad a la tolerancia.** Votos finales de cada candidato según la tolerancia base de la población (promedio de 20 repeticiones). Con tolerancia baja casi nadie cambia de opinión y gana el centro. Con tolerancia alta el centro se queda sin votos y gana uno de los extremos. El resultado depende mucho de este parámetro.

![Sensibilidad a la tolerancia](imagenes/sensitivity.png)

## Autor

**Tonatiuh Liera**

Contacto: [LinkedIn](https://www.linkedin.com/in/tonatiuh-liera-374355438/)

## Créditos

La estructura del modelo de Monte Carlo (población por edades, función de probabilidad y votación) proviene del repositorio [giccunam/trends](https://github.com/giccunam/trends). Sobre esa base se agregó el rasgo de ideología y la dinámica de opinión.

Parte del código de este proyecto se desarrolló con la asistencia de **Claude** (Anthropic), mediante Claude Code. Claude participó en la implementación del rasgo de ideología, la tolerancia individual, la lectura de los datos del INEGI y de LAPOP, las visualizaciones, las animaciones y el análisis de sensibilidad.

## Referencias

- Pabjan, B. y Pękalski, A. (2008). Model of opinion forming and voting. *Physica A: Statistical Mechanics and its Applications*, 387(24), 6183-6189. https://doi.org/10.1016/j.physa.2008.07.003 · [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0378437108006079)
- Márquez, J. y Aparicio, F. J. (2010). Un modelo Monte Carlo para la Cámara de Diputados en México. *Política y Gobierno*, 17(2). [SciELO](https://www.scielo.org.mx/scielo.php?script=sci_arttext&pid=S1665-20372010000200005)
- Parametria. (2024). La explicación más obvia: el voto de bolsillo. [parametria.com.mx](https://parametria.com.mx/la-explicacion-mas-obvia-el-voto-de-bolsillo/)
- Ortega, C. (s.f.). Comportamiento electoral: qué es, factores clave y cómo medirlo. *QuestionPro Blog*. [questionpro.com](https://www.questionpro.com/blog/es/comportamiento-electoral/#Factores_que_determinan_el_comportamiento_del_votante)
- Ortega, C. (s.f.). Predicción del voto: metodología, herramientas y precisión electoral. *QuestionPro Blog*. [questionpro.com](https://www.questionpro.com/blog/es/prediccion-del-voto/#Como_se_estructura_un_estudio_de_prediccion_electoral_riguroso)
