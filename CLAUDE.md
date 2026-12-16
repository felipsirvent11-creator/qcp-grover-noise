# Guía para Claude: proyecto QC&P «Grover bajo ruido» (`QCP_project.ipynb`)

> **Para quién es este documento.** Para el Claude (Claude Code u otro asistente) que va a trabajar en este proyecto junto a uno de los cuatro autores. Explica qué hace el notebook, en qué estado está, qué contrato tiene cada función, cómo se conectan los experimentos, qué decisiones ya están tomadas y en qué puntos es fácil equivocarse.
> Léelo entero antes de tocar el notebook. Este archivo es el `CLAUDE.md` del repositorio, así que Claude Code lo carga automáticamente en cada sesión.

> **Versión fusionada (2 de diciembre de 2026).** Une el `CLAUDE.md` del repositorio con el `CLAUDE.md` de planificación de Adrián. Las contradicciones se han resuelto así (decisión de Adrián, 2 de diciembre): **todo el código va en el `.ipynb`**, el grupo es de **cuatro autores** y los **nombres y firmas de las funciones son los de la versión de Adrián** (§6). Lo que queda pendiente está en el §14.

> **Estructura del código.** Todo el código vive en el notebook: **no hay módulos `.py` aparte** (el paquete `qcp/` se borró el 16 de diciembre).

> **Estilo pedido por Adrián (16 de diciembre).** Código simple y fácil de seguir, riguroso pero sin abstracciones complejas ni contenido de más. Se respeta estrictamente la estructura de celdas: no se añaden ni se mueven celdas.

---

## 0. Resumen rápido

- **Título** (una pregunta, que es la que el trabajo responde): *How many Grover iterations should we run on noisy quantum hardware?* Subtítulo: *How topology, oracle decomposition and error mitigation shift the optimum, from noisy simulation to IBM Quantum hardware*. Respuesta corta: una iteración menos que en el caso ideal ($k^\ast=k_\text{ideal}-1$ en `ibm_fez` para n=4 y 5), lo que ahorra un 33–39 % de consultas al oráculo.
- **Qué es.** El proyecto final de la asignatura *Quantum Computing and Programming* (QC&P) del Máster en Información Cuántica, curso 2026–27. El tema es la optimización del algoritmo de Grover con ruido: cuántas iteraciones conviene ejecutar de verdad cuando hay ruido, y cómo cambian ese número la topología de qubits, la descomposición de la puerta multicontrolada Z (MCZ) y la mitigación de errores. Se trabaja con simulación y con hardware real de IBM.
- **En qué estado está (16 de diciembre de 2026).** El código está **completo**:
  - Están implementadas todas las funciones de la Parte I (L1–L8), los experimentos E1–E7 y la Parte III.
  - El notebook se ejecuta de arriba abajo sin errores con `SKELETON = True` y con `SKELETON = False` (probado en `FAST_MODE`).
  - Las 5 comprobaciones previas pasan.
  - Ejecución completa hecha (`FAST_MODE = False`, unos 16 min); las CSV están en `results/` y las figuras en `figures/`.
  - **Hardware hecho en `ibm_fez`** (16 dic.): piloto (16 circuitos, 20 s) y ejecución principal (62 circuitos, 71 s). Los 52 registros están en `HARDWARE_DATA` (apéndice) y en `results/hardware_raw_20261216_1120.json` y `..._1145.json`. Quedan 509 s de QPU en el periodo.
  - **Resultado clave:** en hardware $k^\ast=2$ (no 3) para n = 4 y $k^\ast\le3$ (no 4) para n = 5, igual que la predicción de E4; $Q=(k+1)/P$ baja un 33 % y un 39 %. La corrección de lectura ayuda (+0,01–0,05); DD empeora P en todos los n ≥ 3.
  - El código se **simplificó** el 16 dic. (sin `MCZ` dict, sin `DeviceNoise`, sin *twirling*, sin `get_service`/`ensure_isa`): §6 describe la versión actual.
  - Redactados con números reales: abstract, interpretaciones E1–E7, discusión, conclusiones y «Use of AI».
  - Siguen en `TODO`: autores y fecha.
- **Lo que hay que hacer.**
  1. Autores y fecha (celda 0); revisar los textos.
  2. Póster (figura `figures/main_figure_poster.pdf`).
  3. No hace falta más hardware.
- **Fechas y peso en la nota.**
  - Informe: entrega el **8 de enero**. Defensa: **11 de enero**.
  - Notebook: 45 % de la nota.
  - Póster de una diapositiva con defensa oral de 2–3 minutos: 15 %.

---

## 1. Reglas no negociables

1. **Solo recursos gratuitos.**
   - Simulación local con `qiskit`, `qiskit-aer` y los *fake backends* de `qiskit_ibm_runtime.fake_provider`.
   - Hardware real solo con el **IBM Quantum Open Plan**: unos **10 minutos de QPU cada 28 días** (`QPU_BUDGET_SECONDS = 600`).
   - No propongas nunca planes de pago (Pay-As-You-Go, Flex, Premium).
2. **El token de IBM no se escribe nunca** en el notebook, en scripts ni en ningún archivo del proyecto. Se guarda una vez, fuera del notebook, con `QiskitRuntimeService.save_account(...)` (o en una variable de entorno), y `QiskitRuntimeService()` lo carga.
3. **Los humanos ejecutan las celdas de hardware.** Con `RUN_HARDWARE = False`, que es el valor por defecto, todo se lee del apéndice. No pongas `RUN_HARDWARE = True` sin que el autor lo pida explícitamente: consume cuota de QPU que no se recupera hasta el siguiente periodo de 28 días.
4. **No instales nada** en la máquina del usuario sin preguntar.
5. **Referencias.** Solo revistas, actas de congreso y libros revisados por pares; **no se admiten preprints** (decisión de Adrián, 2 de diciembre), y cada una verificada (con su DOI) antes de citarla. Las 15 referencias actuales ya están en formato IEEE con DOI; no inventes ninguna más. Si añades una nueva, verifica primero que existe. El objetivo es tener entre 12 y 15, con los artículos principales de los últimos 3–5 años.
6. **Idioma del notebook:** inglés británico, técnico y conciso (*optimisation*, *behaviour*, *modelled*...). Este documento está en español, pero todo lo que escribas dentro del notebook va en inglés británico.
7. **Reproducibilidad.**
   - Semilla fija (`SEED = 1234`).
   - Todo el notebook tiene que ejecutarse de arriba abajo sin errores.
   - Cada resultado estocástico lleva barras de error.
   - Versiones de los paquetes fijadas e impresas en el notebook.
8. **Valida en el *fake backend*** cada circuito antes de enviarlo a hardware *(de la versión de Adrián)*.
9. **Con los autores, habla en castellano.** Si una tarea es solo estructural, no implementes la lógica *(de la versión de Adrián)*.
10. **La sección «Use of AI»** del notebook (al final de las referencias) es obligatoria. Apunta qué partes has hecho tú (estructura, código, revisión, búsqueda de referencias) para que los autores puedan rellenarla con honestidad.

---

## 2. Pregunta de investigación, hipótesis y estructura narrativa

**Pregunta.** ¿Cómo desplazan la topología, la descomposición de la MCZ y la mitigación de errores el número óptimo de iteraciones de Grover ($k^\ast$) y la probabilidad máxima de éxito ($P_\max$)? ¿Se mantiene ese desplazamiento al pasar de la simulación ruidosa al hardware real de IBM?

| | Hipótesis | Se prueba en |
|---|---|---|
| **H1** | El ruido desplaza $k^\ast$ hacia valores menores, y el desplazamiento crece con $\varepsilon\,G_\text{it}$ (error por puerta de dos qubits × puertas de dos qubits por iteración). | E3, E4 |
| **H2** | Las descomposiciones de la MCZ con ancillas reducen $G_\text{it}$, pero pueden perder esa ventaja en topologías poco conectadas. | E2, E3 |
| **H3** | La topología fija $G_\text{it}$ a través de los SWAPs que necesita; all-to-all es la cota inferior. | E2 |
| **H4** | La mitigación recupera parte de $P_\max$. La corrección de lectura **no** debería mover $k^\ast$; el desacoplamiento dinámico (DD) y la extrapolación a ruido cero (ZNE) sí pueden. | E5, E6 |

**«Escalera de realismo».** En cada peldaño se mide cuánto se alejan $k^\ast$ y $P_\max$ de los valores ideales.

| Peldaño | Escenario | Experimento |
|---|---|---|
| R0 | Simulación ideal | E1 |
| R1 | Ruido despolarizante simple, con intensidad $\varepsilon$ ajustable | E3 |
| R2 | Ruido realista copiado de un dispositivo IBM (*fake backend* `FakeFez`) | E4 |
| R3 | R2 con mitigación | E5 |
| R4 / R5 | Hardware real de IBM, sin y con mitigación | E6 |

**Hilo argumental del póster:** teoría ideal → el ruido mueve el óptimo → qué optimizaciones recuperan rendimiento → si se mantiene en hardware real.

**Figura clave del póster:** $P(k)$ frente a $k$ en un mismo eje para la teoría ideal, la simulación calibrada y el hardware, con $k_\text{ideal}$ y $k^\ast$ marcados (`plot_main_figure(4)`). Además, una tabla comparativa y tres conclusiones.

---

## 3. Física necesaria (resumen operativo)

### 3.1 Notación (celda 5 del notebook)

| Símbolo | Significado |
|---|---|
| $n$, $N=2^n$ | qubits de búsqueda; tamaño del espacio |
| $M$ | número de estados marcados |
| $\theta$ | ángulo de Grover, $\sin\theta=\sqrt{M/N}$ |
| $k$ | número de iteraciones de Grover |
| $P(k)$ | probabilidad de éxito (probabilidad de medir un estado marcado) |
| $k_\text{ideal}$ | $k$ óptimo sin ruido |
| $k^\ast$, $P_\max$ | $k$ óptimo y máximo de $P(k)$ en un escenario ruidoso dado |
| $G_0$, $G_\text{it}$ | puertas de dos qubits fuera de las iteraciones; puertas de dos qubits que añade cada iteración (medidas tras compilar) |
| $\varepsilon$ | error por puerta de dos qubits |
| $E=\varepsilon\,G_\text{it}\,k_\text{ideal}$ | número esperado de errores de dos qubits a lo largo de las $k_\text{ideal}$ iteraciones |

### 3.2 Caso ideal

- **Estado inicial.** $|s\rangle=H^{\otimes n}|0\rangle^{\otimes n}=\cos\theta\,|\beta\rangle+\sin\theta\,|\alpha\rangle$, donde $|\alpha\rangle$ es la superposición uniforme de los estados marcados y $|\beta\rangle$ la de los no marcados.
- **Oráculo** $O$: refleja respecto a $|\beta\rangle$, es decir, cambia el signo de los estados marcados.
- **Difusor** $D=2|s\rangle\langle s|-I$: refleja respecto a $|s\rangle$. Una iteración $G=DO$ es una rotación de $2\theta$.
- **Probabilidad de éxito:** $P(k)=\sin^2\big((2k+1)\theta\big)$.
- **Número óptimo de iteraciones:** $k_\text{ideal}=\text{round}\big(\pi/(4\theta)-1/2\big)\approx(\pi/4)\sqrt{N/M}$.
- **Sobrerrotación.** $P(k)$ es periódica en $k$: más iteraciones no siempre es mejor, ni siquiera sin ruido.
- **Caso excluido.** Con $M=N/2$ se tiene $\theta=\pi/4$ y no hay amplificación, así que no se estudia.

Valores de referencia (tabla de la celda 7). Úsalos como test:

| n | M | θ (rad) | k_ideal | P(k_ideal) |
|---|---|---|---|---|
| 2 | 1 | 0.5236 | 1 | 1.0000 |
| 3 | 1 | 0.3614 | 2 | 0.9453 |
| 3 | 2 | 0.5236 | 1 | 1.0000 |
| 4 | 1 | 0.2527 | 3 | 0.9613 |
| 4 | 2 | 0.3614 | 2 | 0.9453 |
| 5 | 1 | 0.1777 | 4 | 0.9992 |
| 5 | 2 | 0.2527 | 3 | 0.9613 |
| 6 | 1 | 0.1253 | 6 | 0.9966 |
| 6 | 2 | 0.1777 | 4 | 0.9992 |

Como $k_\text{ideal}$ solo va de 1 a 6 en los tamaños que se pueden ejecutar en hardware, **un desplazamiento de una sola iteración ya es un efecto grande**.

### 3.3 Modelo analítico con ruido (L2): el núcleo teórico del proyecto

- **Supuesto.** Despolarizante global: cada puerta de dos qubits falla con probabilidad $\varepsilon$, y un fallo convierte el estado en $I/N$.
- **Fidelidad tras $k$ iteraciones:** $F(k)=(1-\varepsilon)^{G_0+kG_\text{it}}\approx e^{-\varepsilon(G_0+kG_\text{it})}$.
- **Probabilidad de éxito con ruido:**
  $$P_\text{noisy}(k)=F(k)\,P(k)+\big(1-F(k)\big)\,\frac{M}{N}.$$
- **Desplazamiento del óptimo.** Al maximizar $\ln P_\text{noisy}$ se obtiene $\cot\big((2k^\ast+1)\theta\big)=\varepsilon G_\text{it}/(4\theta)$. De ahí:
  $$\Delta k\approx\frac{\varepsilon G_\text{it}}{8\theta^2},\qquad\frac{\Delta k}{k_\text{ideal}}\approx\frac{2E}{\pi^2},\qquad E=\varepsilon\,G_\text{it}\,k_\text{ideal}.$$
  Las tres predicciones:
  1. El óptimo siempre baja: con ruido conviene parar antes.
  2. Todo depende solo de $E$. Si se representa $\Delta k/k_\text{ideal}$ frente a $E$, todas las configuraciones deberían caer sobre la misma recta (figura `E3_shift`).
  3. Como $k$ es entero, el óptimo solo cambia cuando $\Delta k\gtrsim 1/2$, es decir, cuando $E\gtrsim\pi^2/(4k_\text{ideal})$.
- **Ejemplo** (celda 9): con $n=5$, $\varepsilon=10^{-3}$ y $G_\text{it}=100$ se obtiene $E=0.4$ y $\Delta k\approx0.3$. El óptimo entero no cambia, pero $P_\max\approx e^{-0.4}\approx0.67$. Con ruido más fuerte la aproximación deja de valer y $k^\ast$ se busca numéricamente con `k_star_model`.
- **Utilidad de Grover (L2.4).** No hay un umbral nítido, porque en este modelo $P_\text{noisy}>M/N$ siempre. Se usan dos criterios:
  - *Visibilidad:* $P_\max-M/N>3\sigma$, con $\sigma=\sqrt{P(1-P)/S}$.
  - *Coste:* el número esperado de llamadas al oráculo hasta acertar es $Q(k)=(k+1)/P_\text{noisy}(k)$, con $Q(0)=N/M$ (adivinar al azar). Grover solo es útil si $Q(k)<N/M$ para algún $k\ge1$. El $k$ que minimiza $Q$ puede ser menor que el que maximiza $P$.
- **Lo que el modelo no incluye:** errores coherentes (se suman en amplitud y pueden mover $k^\ast$ en cualquier dirección), errores de lectura y diferencias de calidad entre qubits. Las discrepancias con el hardware sirven para medir cuánto pesan estos efectos.

### 3.4 Construcción de los circuitos (L1.4–L1.5)

- **Oráculo para un estado marcado $w$:** puertas X en los qubits donde $w$ tiene un 0, luego MCZ, luego las mismas X. Con $M$ estados marcados se repite el bloque $M$ veces, así que cuesta $M$ MCZ.
- **Difusor:** $H^{\otimes n}X^{\otimes n}\,\text{MCZ}\,X^{\otimes n}H^{\otimes n}=-(2|s\rangle\langle s|-I)$. Introduce una fase global $-1$ que no afecta a las medidas, pero hay que tenerla en cuenta al comparar operadores. `Operator.equiv` ignora la fase global.
- **MCZ a partir de MCX:** $\text{MCZ}=H_t\,\text{MCX}\,H_t$, con el objetivo en el qubit $n-1$ y los controles en $0..n-2$.
- **Descomposiciones** (`mcz_circuit(n, mcz)`, con `MCZ_METHODS`; están implementadas las tres primeras):

| Método | Herramienta de Qiskit | Ancillas | Ref. |
|---|---|---|---|
| `noancilla` | `MCXGate`, que el transpilador descompone automáticamente | 0 | [8] |
| `vchain` | `synth_mcx_n_clean_m15` (cadena de Toffolis con ancillas limpias) | crecen con $n$ (en principio $n_\text{ctrl}-2$) | [9] |
| `linear` | `synth_mcx_noaux_sp22` (profundidad lineal) | 0 | [10] |
| `approx` | descomposición aproximada (ampliación opcional, **no implementada**) | 0 | Silva *et al.*, IEEE TCAD 2024 (verificar DOI) |

Los recuentos de puertas **no se toman de los artículos: se miden** tras compilar (E2). Las ancillas nunca se miden.

---

## 4. Mapa del notebook, celda a celda

| Celda | Tipo | Contenido |
|---|---|---|
| 0 | md | Título, motivación, pregunta, hipótesis H1–H4, escalera R0–R5, organización, cómo ejecutarlo |
| 1–3 | md/code | **Parte 0, configuración:** imports + versiones (2), *flags* y constantes (3) |
| 4 | md | Notación y convenciones (orden de bits, `cx`) |
| 5 | md | Índice de la Parte I (L1–L8) |
| 6–7 | md/code | **L1** Grover: teoría y funciones de circuito |
| 8–9 | md/code | **L2** Modelo analítico y sus funciones |
| 10–11 | md/code | **L3** Compilación y topologías |
| 12–13 | md/code | **L4** Modelos de ruido |
| 14–15 | md/code | **L5** Ejecución (exacta, con *shots*, hardware) |
| 16–17 | md/code | **L6** Supresión y mitigación (DD, *twirling* explicado pero **no usado**, corrección de lectura, ZNE) |
| 18–19 | md/code | **L7** Métricas |
| 20–21 | md/code | **L8** Guardado y gráficas |
| 22–23 | md/code | **Comprobaciones previas** (5 bloques de *asserts*) |
| 24 | md | **Parte II**: cómo se conectan los experimentos |
| 25–29 | | **E1** Grover ideal frente a teoría |
| 30–34 | | **E2** Coste de compilación |
| 35–39 | | **E3** Ruido despolarizante |
| 40–44 | | **E4** Ruido realista del dispositivo y compilación única de los circuitos de hardware |
| 45–49 | | **E5** Mitigación en simulación |
| 50–54 | | **E6** Hardware real de IBM |
| 55–59 | | **E7** Comparación modelo / simulación / hardware |
| 60 | md | Extensiones opcionales |
| 61–63 | md/code | **Parte III, síntesis:** tabla resumen y figura principal del póster |
| 64 | md | Discusión, conclusiones, **referencias [1]–[15]**, «Use of AI» |
| 65–66 | md/code | **Apéndice:** `HARDWARE_DATA` (resultados de hardware guardados en el propio notebook) |

Cada experimento tiene siempre **cinco celdas**: pregunta → parámetros → ejecución → figura → interpretación. Respeta este patrón y **no añadas celdas** (decisión de Adrián, 16 de diciembre).

---

## 5. Configuración global (celda 3)

```python
SEED = 1234
SKELETON = True        # True: solo define funciones; las comprobaciones y los experimentos no se ejecutan
RUN_HARDWARE = False   # True: envía trabajos a IBM (consume QPU). NO lo cambies tú.
USE_CACHE = True       # si existe results/<name>.csv, lo carga en vez de recalcular
FAST_MODE = False      # tamaños pequeños para depurar
RESULTS_DIR = Path("results"); FIG_DIR = Path("figures")   # rutas relativas al directorio de trabajo
N_VALUES_SIM     = [2,3,4] if FAST_MODE else [2,3,4,5,6]     # n simulados
N_VALUES_COMPILE = [3,4,5] if FAST_MODE else [3,4,5,6,7,8]   # n que solo se compilan (E2)
SEEDS = [SEED + i for i in range(2 if FAST_MODE else 5)]     # semillas del transpilador / simulador
SHOTS_SIM = 4000; SHOTS_HW = 4000
TARGET_BACKEND = "ibm_fez"; FAKE_BACKEND_NAME = "FakeFez"   # Heron r2, 156 qubits; en el Open Plan desde oct. 2025
QPU_BUDGET_SECONDS = 600
```

- Si `ibm_fez` no está disponible, se cambian **a la vez** `TARGET_BACKEND` y `FAKE_BACKEND_NAME` (`ibm_kingston`/`FakeKingston`, `ibm_marrakesh`/`FakeMarrakesh`).
- Todas las celdas de ejecución están protegidas con `if not SKELETON:`.
- Para desarrollar: `SKELETON = False` + `FAST_MODE = True`. Para la ejecución final: `FAST_MODE = False`.

---

## 6. Contrato de cada función (Parte I, tal como está implementada)

Mantén **las firmas y el orden de los argumentos**: otras celdas dependen de ellos. El código es deliberadamente simple (bucles + `load_or_run`); no reintroduzcas marcos genéricos.

### L1: circuitos (celda 7)

| Función | Contrato |
|---|---|
| `MCZ_METHODS`, `mcz_circuit(n, mcz="noancilla")` | `"noancilla"`, `"vchain"` y `"linear"`. Devuelve `H(t)·MCX·H(t)`, con los controles en $0..n-2$, el objetivo en $n-1$ y las ancillas después; `mcz_circuit(n, mcz).num_qubits` da datos + ancillas. `approx` **no está implementada** (era opcional). |
| `flip_zeros(qc, w)` | X en los qubits donde `w` tiene un 0. |
| `oracle(n, marked, mcz)`, `diffuser(n, mcz)` | Un bloque X·MCZ·X por estado marcado / `H X MCZ X H`. |
| `grover_circuit(n, marked, k, mcz="noancilla", measure=True)` | $H^{\otimes n}$ y luego $k$ veces (oráculo + difusor). Mide solo los datos. Guarda `metadata = {n, marked, k, mcz}`, que sobrevive a `transpile` y a `qpy`. |
| `choose_marked(n, M, seed)` | M estados al azar, reproducibles (E1, E2, E3). |
| `hw_marked_states(n, count)` | Estados deterministas `"0…01"`, `"1…1"` y `"…0101"` (E4, E6). |

Notas:
- **Orden de bits.** El qubit `i` corresponde a `w[n-1-i]`.
- **`vchain`** (`synth_mcx_n_clean_m15`) recurre a `noancilla` para $n\le3$.
- **`linear`** (`synth_mcx_noaux_sp22`) da **exactamente** los mismos recuentos que `noancilla` en Qiskit 2.6.2: la descomposición por defecto de `MCXGate` ya es la de [10].

### L2: modelo analítico (celda 9)

`grover_theta`, `p_ideal(n, M, k)`, `k_ideal(n, M)` (robusta: compara floor y ceil), `fidelity_model(k, eps, G0, G_it)`, `p_noisy_model(k, n, M, eps, G0, G_it)` (**`k` va primero**), `k_star_model(n, M, eps, G0, G_it, k_max=None) -> (k*, P_max)`, `expected_queries(k, P) = (k+1)/P`, `fit_eps(k, P, n, M, G0, G_it) -> (eps, eps_err)` (`curve_fit`, `bounds=(0, 1)`) y `p_ideal_qutip(n, marked, k)`.

- **Fondo del modelo:** $(1-F)\,M/N$.
- Se quitaron `expected_cost` y `k_cost_opt`: el criterio de coste es $Q(k)$ (L2.4).

### L3: compilación (celda 11)

| Función | Contrato |
|---|---|
| `TOPOLOGIES` | `all2all`, `line`, `grid`, `heavyhex` (d impar mínimo) y `fake_backend` (la `Target`). |
| `BASIS_GATES`, `FAKE_BACKEND` | `["cz", "rz", "sx", "x"]` y la instancia global `fake_provider.<FAKE_BACKEND_NAME>()`. |
| `compile_circuit(qc, topology, opt_level=1, seed=SEED, initial_layout=None) -> (qc_t, metrics)` | `generate_preset_pass_manager`. Las métricas son `cx`, `depth`, `depth_2q`, `n_physical` y `compile_time`; los SWAPs se calculan en E2 comparando con `all2all`. |
| `circuit_metrics(qc)`, `is_2q_gate(instr)`, `active_qubits(qc)` | Las puertas de 2 qubits excluyen `barrier`, `delay`, `measure` y `reset`. |
| `data_qubits_physical(qc)` | Qubit físico de cada qubit de datos **al final** del circuito (`layout.final_index_layout()[:n]`). |

`best_layout_from_calibration` **se quitó**: con `optimization_level ≥ 1` y `backend=`, el transpilador ya elige un layout teniendo en cuenta el ruido.

### L4: ruido (celda 13)

`make_noise(kind, eps=0.0, thermal=True)` con `NOISE_MODELS = ["ideal", "depol", "calibrated"]`:

| `kind` | Qué devuelve |
|---|---|
| `"ideal"` | `None` |
| `"depol"` | `NoiseModel`: ε en las puertas de 2 qubits y ε/10 en `sx`, `x` (`rz` es virtual y no tiene error) |
| `"calibrated"` | El diccionario `{"thermal": thermal}`; el `NoiseModel` real se construye después para los qubits usados |

`calibrated_noise(physical, thermal)` construye el `NoiseModel` **solo de esos qubits físicos**, con los mismos errores que `NoiseModel.from_backend` (precalculados en `DEVICE_GATE_ERRORS` y `DEVICE_READOUT`):
- errores de puerta y de lectura;
- relajación T1/T2 en los `delay`, mediante un `RelaxationNoisePass`.

`readout_matrix(q)` da la matriz 2×2 de lectura del qubit físico `q` (la usa `run_exact`).

### L5: ejecución (celda 15)

| Función | Contrato |
|---|---|
| `compact_circuit(qc) -> (qc_small, kept_physical)` | Quita los qubits inactivos. **Imprescindible**: la matriz densidad de 156 qubits no cabe en memoria. |
| `noise_for(noise, keep)` | Si `noise` es el diccionario `calibrated`, construye `calibrated_noise(keep, ...)`; si no, lo devuelve tal cual. |
| `readout_matrix_total(A_list)` | $A_\text{tot}=A_{n-1}\otimes\cdots\otimes A_0$. |
| `run_exact(qc, noise=None)` | Probabilidades exactas de los qubits de datos: `Statevector` sin ruido, matriz densidad con ruido. Con `calibrated`, la lectura **se aplica analíticamente** ($p\to A_\text{tot}p$), así que `P_exact` y `P_shots` describen el mismo experimento. |
| `run_sampler(qc, noise, shots, seed)` | *Counts* de un circuito ya medido. |
| `schedule_circuit(qc)` | `ALAPScheduleAnalysis` + `PadDelay` con la `target` de `FAKE_BACKEND`, para que los qubits en espera sufran T1/T2. |
| `keep_info(new, old)` | Copia `metadata` y `layout` del circuito original. |
| `run_hardware(circuits, dd=False)`, `snapshot_calibration(backend, qubits)` | Hardware: `QiskitRuntimeService().backend(TARGET_BACKEND)`, `Batch` + `SamplerV2`, `SHOTS_HW`. Con `dd=True` se usa XY4. Hace `assert RUN_HARDWARE`. `quantum_seconds = job.usage()`. |

Ojo: `PassManager.run` pierde el `layout` de un circuito ya compilado. Por eso `schedule_circuit`, `apply_dd` y `fold_gates` usan `keep_info`.

### L6: mitigación (celda 17)

`MITIGATIONS = ["none", "readout", "dd", "zne", "dd+readout"]`.

| Función | Contrato |
|---|---|
| `apply_dd(qc)` | Planifica e inserta un eco X–X solo en los qubits activos. **XY4 no se puede usar en simulación**: `PadDynamicalDecoupling` la rechaza en Heron porque la Y no es nativa (comprobado). |
| `fold_gates(qc, scale)` | $U(U^\dagger U)^m$ con barreras y un `BasisTranslator` sin reoptimizar, así que el resultado queda en la base nativa (sin `sxdg`). |
| `readout_cal_circuits(qubits)`, `readout_matrices_from_counts(c0, c1, n)`, `readout_calibration(noise, qubits, shots, seed)`, `mitigate_readout(counts, cal)` | Calibración de lectura **sobre los mismos qubits físicos** (circuitos de `FAKE_BACKEND.num_qubits` qubits). |

El *twirling* (L6.2) se explica pero **no se usa** (decisión del 16 dic.: presupuesto de QPU y comparabilidad con la simulación).
| `zne_extrapolate(scales, values, method="exponential"\|"linear", floor)` | El ajuste exponencial es el principal; el lineal se guarda en la columna `P_lin`. |

### L7: métricas (celda 19)

`normalise`, `success_prob`, `binom_err`, `k_opt_from_curve(df, col="P")`, `as_vectors`, `sso`, `tvd` y `marked_is_mode(probs, marked, shots)`. Se quitaron `hellinger` y `utility_margin`.

### L8: infraestructura (celda 21)

`flat_marked(marked)` (`"101|011"`), `load_or_run(name, fn)` (caché CSV en `results/`), `PALETTE` (Okabe-Ito), `set_plot_style()`, `integer_k_axis(ax)` y `savefig(fig, name)`.

Se quitaron `Spec`, `spec_hash`, `cached`, `expand_grid` y `sweep`, para mantener el código simple.

**Esquema común de columnas:** `n, M, marked, k, mcz, topology, opt_level, seed, noise, eps, mitigation, shots, P, P_err, cx, depth`.

---

## 7. Comprobaciones previas (celda 23)

Todas pasan (unos 10 s):

1. `noancilla` y `linear` son equivalentes a la MCZ ideal (`Operator.equiv`) para n = 2–5. `vchain` se comprueba en el subespacio con las ancillas en $|0\rangle$ (con `Statevector`, dentro de la celda).
2. La simulación ideal reproduce $\sin^2((2k+1)\theta)$ hasta $10^{-9}$ (n = 2–5, M = 1–2, con las tres MCZ) y coincide con QuTiP.
3. Compilar sobre `line` conserva el operador.
4. Límites del modelo: `eps=0` da la P ideal y `eps` grande da $M/N$.
5. Un circuito compilado para FakeFez da la misma $P$ en exacto y con *shots*: la compactación funciona.

---

## 8. Experimentos (Parte II) y flujo de datos

```
E1 (R0) ── valida los circuitos y la teoría
E2 ── compila MCZ × topología × opt_level × semillas ──► slopes_E2 ──► BEST_CONFIGS, WORST_CONFIGS
E3 (R1) ◄── las mejores y peores configuraciones (n ∈ E3_N): ruido despolarizante, ajuste de ε, Δk/k frente a E
E4 (R2) ── build_hw_circuits() → HW_CIRCUITS (results/hw_circuits.qpy) ──► predicción de P(k), K_STAR_PRED
   ├──► E5 (R3) mitigación sobre HW_CIRCUITS ──► HW_MITIGATIONS (provisional)
   └──► E6 (R4/R5) hardware: los mismos HW_CIRCUITS
E7 ◄── compare_sim_hw(df_E4, df_E6), dk_star_table
Parte III ◄── summary_table(), plot_main_figure(MAIN_N)
```

| Exp. | Parámetros | Funciones extra | Caché | Figuras |
|---|---|---|---|---|
| **E1** | n ∈ `N_VALUES_SIM`, M ∈ {1, 2}, k = 0..3·k_ideal | — | `E1_ideal` | `E1_ideal` |
| **E2** | n ∈ `N_VALUES_COMPILE`, k ∈ {1, 2, 3}, 3 MCZ × 5 topologías × opt ∈ {0, 1, 3} × `SEEDS` (4050 compilaciones) | `gate_slopes`, `best_configs(slopes, worst=False)` | `E2_compilation` | `E2_compilation` |
| **E3** | `E3_N = [3,4,5]`, M = 1, ε ∈ {1e-4 … 1e-2}, k = 0..2·k_ideal, exacto | `analyse_E3` | `E3_depolarising` | `E3_curves`, `E3_shift` |
| **E4** | n = 2–5, 3 estados marcados, k = 0..k_ideal+1, `E4_OPT_LEVEL = 3`, T1/T2 off/on (con T1/T2 on se planifica el circuito) | `build_hw_circuits`, `analyse_E4` | `E4_calibrated` + `hw_circuits.qpy` | `E4_calibrated` |
| **E5** | 5 mitigaciones, ZNE {1, 3, 5}, `E5_SEEDS = SEEDS[:3]`, todos los circuitos planificados | `analyse_E5` | `E5_mitigation` | `E5_mitigation` |
| **E6** | `E6_STAGE = "pilot"` (n ∈ {2, 3}, k ∈ {0, k_ideal}, 1 estado; **hecho**) → `"main"` (n ∈ {3, 4, 5}, 4 valores de k, 2 estados; **pendiente**, ya seleccionado). `E6_SECONDS_PER_CIRCUIT = 1.5` (medido en el piloto) | `resolve_k`, `select_E6_circuits`, `run_E6_on_hardware`, `load_hardware_data`, `hardware_to_df` | `E6_hardware.csv` (solo de registro) | `E6_hardware` |
| **E7** | dP, SSO, TVD, Δk* | `compare_sim_hw`, `dk_star_table` | — | `E7_comparison` |

Notas:
- **Detalles de E4:** para cada (n, estado marcado) se compila primero `k = k_ideal`, y su layout inicial se reutiliza para todos los k. Así todos los k y la calibración de lectura usan los mismos qubits físicos.
- **E6 en hardware:** se envía un trabajo sin DD que incluye los circuitos de calibración de lectura y, si `HW_MITIGATIONS` lleva DD, otro trabajo con DD. `readout` y `dd+readout` se calculan después, a partir de los *counts* de calibración.
- **`HARDWARE_DATA`:** el apéndice va **después** de E6. Por eso `load_hardware_data()` usa `HARDWARE_DATA` si ya existe y, si no, lee `results/hardware_raw_*.json`, que guarda cada envío. Hay que copiar esos registros al apéndice.
- **`HW_MITIGATIONS = ["none", "dd+readout"]`** (decidido el 16 dic.): la lectura es lo más rentable en E5, ZNE es demasiado caro e incierto, y DD solo se puede juzgar en hardware (§9.4). En el piloto, DD empeoró n = 3 (0,732 → 0,690); la ejecución principal lo vuelve a medir con n = 3–5.
- **Con n = 2 y `optimization_level = 3`,** el transpilador resintetiza toda la unitaria de 2 qubits con ≤3 CZ, así que $G(k)$ no crece con k. `analyse_E4` no ajusta ε en ese caso, y en hardware n = 2 no mide el efecto de las iteraciones.

### Observaciones de la ejecución de prueba (`FAST_MODE`; no son resultados finales)
- **E1:** concordancia exacta hasta $4\cdot10^{-16}$; el 94 % de los puntos con *shots* cae dentro de 2σ.
- **E2:** `vchain` tiene el menor $G_\text{it}$ en **todas** las topologías, incluidas `line` y `heavyhex`, lo que va en contra de la segunda parte de H2. En algunas configuraciones, $G(3)$ se aparta ±10 puertas de la recta: es variabilidad de SABRE, no un fallo.
- **E3:**
  - Con k entero, $k^\ast$ baja cuando el óptimo continuo $\pi/(4\theta)-1/2-\Delta k$ cruza un semientero. Con n = 4 el óptimo continuo es 2,61, así que el salto llega mucho antes de lo que marca $2E/\pi^2$. La figura `E3_shift` muestra también la predicción del modelo L2 con k entero, que coincide con todos los puntos.
  - El ε ajustado / ε de entrada está entre 0,95 y 1,2.
- **E5:** DD apenas aporta en simulación (≈ +0,001, como se esperaba); la corrección de lectura ≈ +0,016; ZNE ≈ +0,14 (n = 3).

---

## 9. Riesgos técnicos y trampas (lee esto antes de tocar el código)

Ordenados por gravedad. **Estado (16 de diciembre):** cada punto indica si ya está resuelto en el código y cómo. Si cambias el código, no rompas estas soluciones.

**Entorno de referencia:** venv `C:\Users\ADRIAN\venvs\qcp` (kernel de Jupyter «Python (qcp)»), con Python 3.13, qiskit 2.6.2, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1 (incluye `FakeFez`) y qutip 5.3.1.

1. **`run_exact` sobre circuitos compilados.**
   - Un circuito compilado para `FakeFez` tiene **156 qubits**, y uno para `heavyhex` tiene 19 o más. Una matriz densidad de 156 qubits es imposible de simular. Hay que trabajar solo con los qubits **activos**: elimina los qubits sin operaciones (Aer tiene *truncation* activado por defecto ⚠️; compruébalo) o remapea el circuito a sus qubits activos.
   - Además, el routing puede usar qubits extra como intermediarios.
   - Para quedarse con los **qubits de datos** tras compilar hace falta la disposición final: `qc_compiled.layout.final_index_layout()` da el qubit físico de cada qubit virtual al final del circuito. Con medidas incluidas antes de compilar, los bits clásicos ya resuelven esto solos.
   - ✅ **Resuelto y comprobado.** La *truncation* de Aer **no** basta: con `save_density_matrix()` sobre todo el registro, Aer pide memoria para 156 qubits y falla. La solución es `compact_circuit` + `calibrated_noise` (L4–L5); la comprobación 5 lo verifica.
2. **El error de lectura no aparece en las probabilidades exactas.** En Aer, el `ReadoutError` actúa sobre las instrucciones `measure`. Las probabilidades guardadas del estado (`save_probabilities`, matriz densidad) **no lo incluyen**.
   - Consecuencia: con `calibrated`, `P_exact ≠ P_shots` de forma sistemática si no se corrige.
   - Solución: o se aplican las matrices de lectura analíticamente sobre las probabilidades exactas ($p\to A_\text{tot}p$), o se documenta que `P_exact` excluye la lectura. Decidid una opción y aplicadla de forma coherente.
   - ✅ **Resuelto.** `run_exact` aplica la lectura analíticamente con `calibrated`.
3. **El ruido en reposo (T1/T2 de los qubits que esperan) solo se simula si el circuito está planificado.** ⚠️ `NoiseModel.from_backend(..., thermal_relaxation=True)` aplica relajación en las puertas y, según tengo entendido, en las instrucciones `delay` mediante un pase interno. Un circuito sin planificar no tiene `delay`, así que **no sufre decoherencia en reposo**.
   - Si en E4 queréis medir «cuánto pesa T1/T2», planificad los circuitos (`ALAPScheduleAnalysis` + `PadDelay` con la `target` del backend) antes de simular.
   - En E5, comparad DD frente a «sin DD» con ambos circuitos planificados, para que la comparación sea justa.
   - ✅ **Resuelto.** `schedule_circuit` se usa en E4 (con T1/T2 on) y en todos los circuitos de E5. Para n = 3, la planificación baja P de 0,826 a 0,794.
4. **DD en simulación casi seguro que no ayuda** (confirmado en la prueba: ΔP ≈ +0,001). El modelo de Aer es markoviano (T1/T2 como canales independientes del tiempo): un eco no puede revertir ese desfase. DD funciona contra ruido de baja frecuencia y contra el *crosstalk* ZZ, y **ninguno de los dos está en el simulador**. Lo esperable en E5 es ΔP ≈ 0, o una ligera pérdida por los errores de las propias puertas X/Y. **Es un resultado físico, no un error de código**, y hay que discutirlo así: el efecto de DD solo puede verse en hardware (E6). L6.1 ya anticipa que se comprobará en E5.
5. **DD con XY4 en una `target` Heron.** `Y` no es nativa (`cz, rz, sx, x`). ✅ **Comprobado:** `PadDynamicalDecoupling` lanza el error *«y in dd_sequence is not supported in the target»*. En simulación se usa `[XGate(), XGate()]` (`apply_dd(qc)`). En hardware, el Sampler se encarga solo (`sequence_type="XY4"`).
6. **ZNE: `inverse()` genera `sxdg`, que no es nativa.** Al plegar un circuito compilado, $U^\dagger$ contiene `sxdg` y `rz(-θ)`.
   - En **hardware**, el circuito se rechaza porque no es ISA.
   - En **simulación**, el `NoiseModel` de `FakeFez` no define ruido para `sxdg`: esas puertas serían ideales y **el ruido no se multiplicaría por 3 o 5**, de modo que la extrapolación quedaría sesgada.
   - Solución: después de plegar, traducid solo la base (un `BasisTranslator` o `sxdg = RZ(π)·SX·RZ(π)` salvo fase global) **sin reoptimizar** y manteniendo las barreras. Las medidas finales hay que quitarlas antes de plegar y volver a añadirlas después.
   - ✅ **Resuelto:** `fold_gates` aplica un `BasisTranslator` tras plegar. Con escala ×3/×5 se multiplican por 3 y por 5 las CZ y no queda ningún `sxdg`.
7. **La calibración de lectura tiene que usar los mismos qubits físicos** que el circuito medido. Con `FakeFez`, el error de lectura cambia de un qubit a otro. Si los circuitos de calibración (todo 0 y todo 1) se compilan con otra disposición, la corrección es incorrecta. Fijad `initial_layout` a la disposición final de los qubits de datos. ✅ **Resuelto:** `readout_calibration` y `readout_cal_circuits` usan `data_qubits_physical(qc)`; en E4 se reutiliza el layout de k_ideal para todos los k.
8. **Comparar el ε ajustado con el de entrada o con el de IBM.**
   - `depolarizing_error(p, 2)` de Aer reemplaza el estado de **2 qubits** por $I/4$, no el registro entero por $I/N$ como supone el modelo L2. Además, con probabilidad $1/16$ el «fallo» deja el estado igual. Por tanto, en E3 el ε ajustado no coincidirá exactamente con el de entrada. Esperad una desviación de orden 10–30 % y discutidla: es una limitación del modelo global. El ε ajustado también absorbe el ruido de 1 qubit (ε/10).
   - Para E7, IBM publica **infidelidad media de puerta** (EPG). Para un canal despolarizante de 2 qubits con parámetro $p$, $r = 3p/4$. Haced explícita la conversión al comparar.
   - Prueba (`FAST_MODE`): el ε ajustado / ε de entrada sale entre 0,95 y 1,2.
9. **G0 y G_it de los circuitos de hardware** se miden sobre `HW_CIRCUITS`, compilados para `FakeFez`, **no** sobre las topologías abstractas de E2. Si no, `fit_eps` en E4, E6 y E7 usa los recuentos equivocados. ✅ **Resuelto** en `analyse_E4`.
10. **La caché puede devolver datos obsoletos.** Con `USE_CACHE = True`, si cambias código o parámetros se seguirá cargando el CSV antiguo: borra `results/<name>.csv` del experimento afectado.
    - Las listas (`marked`) se guardan en CSV como el texto `"['101']"`. Usad una representación plana, por ejemplo `"101|011"`, o parseadlas al cargar. ✅ **Resuelto:** `flat_marked`.
    - **Ojo:** `results/hw_circuits.qpy` también es caché. Si cambias L1, L3 o los parámetros de E4, bórralo junto con `E4_calibrated.csv` y `E5_mitigation.csv`.
11. **`HW_CIRCUITS` no se guarda en caché**: se recompila en cada ejecución. Con la misma versión y la misma semilla debería salir lo mismo, pero para garantizar que la simulación y el hardware usan **exactamente** los mismos circuitos, serializadlos con `qiskit.qpy` (por ejemplo en `results/hw_circuits.qpy`) en cuanto se envíen a IBM, y cargadlos de ahí. ✅ **Resuelto:** `build_hw_circuits` los guarda y los vuelve a cargar con `qpy`.
12. **Memoria de la matriz densidad:** $16\cdot4^q$ bytes. 10 qubits ≈ 17 MB, 12 ≈ 270 MB, 13 ≈ 1 GB y 14 ≈ 4 GB. `vchain` con n = 6 ya son 9 qubits de datos más ancillas, y el routing puede añadir más. Para E3 y E4, limitad n o pasad a *shots*.
13. **Tiempo de E2.** Son 4050 transpilaciones, algunas con `optimization_level=3` y n = 8. Puede tardar decenas de minutos. Por eso existe la caché; con `FAST_MODE` (810 compilaciones) tarda unos 17 s.
14. **Cuota de QPU.**
    - Antes de enviar, contad circuitos × *shots*. El piloto sirve también para **medir el tiempo real de QPU por circuito** (consultad el uso del trabajo en el objeto `job`), y con ese dato decidir el tamaño de la ejecución principal.
    - Los circuitos de calibración de lectura van en el mismo `Batch`.
    - No se reenvía nada que ya esté en `HARDWARE_DATA`.
15. **Registro obligatorio de cada ejecución de hardware**, en `HARDWARE_DATA` del apéndice: backend, fecha, job IDs, disposición física, *shots*, *counts* (solo de los qubits de datos, en orden de Qiskit) y calibración (T1, T2, error de 2 qubits y error de lectura de esos qubits). El token nunca se guarda ahí.

---

## 10. Próximos pasos (el código ya está implementado)

Hecho: ejecución completa, cuenta guardada, piloto en `ibm_fez` (20 s de QPU; después quedaban unos 580 s del periodo de 28 días), `E6_SECONDS_PER_CIRCUIT`, `HW_MITIGATIONS` y toda la redacción salvo autores y fecha.

Hecho también: ejecución principal en hardware (62 circuitos, 71 s de QPU), registros en `HARDWARE_DATA` y en `results/`, textos de E6, E7, discusión, conclusiones y abstract.

1. Autores y fecha (celda 0).
2. Póster.

Después de cada cambio, el notebook debe seguir ejecutándose de arriba abajo con `SKELETON = True`.

---

## 11. Convenciones de estilo del código

- **Código simple** (decisión de Adrián, 16 de diciembre): bucles claros y comentarios breves, sin marcos genéricos ni celdas nuevas.
- Respeta la estructura de bloques comentados `# ---------- Lx: ... ----------` y las docstrings existentes. Si cambias el comportamiento de una función, actualiza su docstring y el markdown de teoría asociado.
- Las funciones `plot_*` devuelven `fig`; el guardado se hace fuera con `savefig`.
- Las figuras llevan ejes etiquetados, se exportan en PDF y llevan barras de error en todo lo estocástico ($\sigma_P$ binomial; std entre semillas en E2).
- Usad siempre `seed_transpiler`, `seed_simulator` y `np.random.default_rng(SEED)`; nada de aleatoriedad sin semilla.
- No escribas resultados inventados ni interpretaciones de experimentos que no se han ejecutado. Las celdas «Interpretation» se rellenan con números reales.

---

## 12. Referencias del notebook (numeración que hay que mantener)

| # | Referencia | Se usa para |
|---|---|---|
| [1] | Grover, STOC 1996 | algoritmo |
| [2] | Preskill, *Quantum* 2018 | NISQ |
| [3] | Zhang, Rao, Yu, Lim, Korepin, *QIP* 2021 | Grover en IBM (NISQ) |
| [4] | AbuGhanem, *Sci. Rep.* 2025 | Grover en IBM a gran escala; SSO; todos los oráculos de 3 qubits |
| [5] | Leng, Yang, Wang, *PRR* 2025 | Grover tolerante al ruido |
| [6] | Nielsen y Chuang, 2010 | teoría y canales |
| [7] | Boyer, Brassard, Høyer, Tapp, 1998 | k óptimo; M desconocido |
| [8] | Barenco et al., *PRA* 1995 | descomposición de MCX |
| [9] | Maslov, *PRA* 2016 | Toffolis de fase relativa (V-chain) |
| [10] | da Silva y Park, *PRA* 2022 | MCX de profundidad lineal |
| [11] | Urbanek et al., *PRL* 2021 | modelo despolarizante global |
| [12] | Li, Ding, Xie, ASPLOS 2019 | SABRE |
| [13] | Cai et al., *RMP* 2023 | revisión de mitigación de errores |
| [14] | Ezzell et al., *PR Applied* 2023 | DD |
| [15] | Temme, Bravyi, Gambetta, *PRL* 2017 | ZNE |

**Candidata de apoyo** *(de la versión de Adrián, todavía no está en el notebook)*: Yang, Raymond y Uno 2022, corrección de lectura. Solo se añade si se verifica que está publicada en una revista revisada por pares, con DOI.

Todas las numeradas tienen DOI en la celda 64. Si cambia la función de síntesis de `linear` (ver §6, L1), revisa que [10] sigue siendo la cita correcta.

---

## 13. Trabajo en grupo (cuatro autores)

- El proyecto está en un repositorio git en GitHub. Las instrucciones de instalación están en `README.md`; después de clonar hay que ejecutar `python tools/setup_git.py` una vez.
- Ese script activa un filtro de git (`tools/strip_notebook_outputs.py`) que **quita las salidas del notebook al hacer commit**: el repositorio solo guarda código y texto, y la copia local conserva las salidas. Con cuatro personas en un único `.ipynb` esto es imprescindible.
- **Un único notebook entre cuatro** se fusiona mal. Para evitar conflictos:
  - Cada autor es dueño de bloques concretos (por ejemplo, uno por persona: L1–L2, L3–L4, L5–L6, L7–L8 + Parte III, y los experimentos repartidos). Nadie edita celdas de otro sin avisar.
  - Una rama por tarea (`git switch -c e3-depol`) y Pull Request a `main`; fusionad a menudo.
  - Instalad `nbdime` (`nbdime config-git --enable`) para ver y resolver diferencias de notebooks celda a celda.
- Flujo: `git pull` → trabajar → commit → `git pull` → `git push`. Commits pequeños y frecuentes.
- Si cambias una firma, una columna del esquema o una constante de la celda 3 (*settings*), **avisa explícitamente**: los experimentos de los demás dependen de ellas.
- Lanzad Jupyter desde la raíz del repositorio: las rutas `results/` y `figures/` dependen de ello.

---

## 14. Decisiones tomadas (2 de diciembre de 2026)

Decididas por Adrián al fusionar las dos versiones:
1. **Todo el código va en el `.ipynb`.** No hay módulos `.py` aparte.
2. **Cuatro autores** (§13).
3. **Nombres y firmas de las funciones: los de la versión de Adrián** (§6). Con ello cambian también el esquema de columnas (`mcz`, `cx`, `swaps`, `backend`), las descomposiciones (se añade `approx`) y la infraestructura de L8 (`Spec`, `cached`, `expand_grid`, `sweep`).
4. **No se admiten preprints** (regla 5).
5. **Notación:** $k^\ast$ en el notebook.

Del repositorio se mantienen, porque la versión de Adrián no decía nada en contra: el nombre `QCP_project.ipynb`, la numeración de referencias del §12, `fit_eps` y el filtro que quita las salidas al hacer commit.

**Tareas que se derivaban de estas decisiones: hechas (16 de diciembre).**
- El código está en las celdas del notebook. Se quitó `%autoreload` y se borró el paquete `qcp/`.
- Las funciones y las columnas llevan los nombres del §6.
- `README.md` está actualizado.

**Decisiones del 16 de diciembre (Adrián):**
1. Código simple y estructura de celdas estricta, sin celdas nuevas. Por eso:
   - L8 se queda en `load_or_run`, `set_plot_style` y `savefig` (sin `Spec`, `cached` ni `sweep`);
   - se quitaron `approx`, `expected_cost`, `k_cost_opt`, `hellinger`, `utility_margin`, `best_layout_from_calibration` y la mitigación `"all"`;
   - las versiones de los paquetes se imprimen en la celda de imports.
2. Dispositivo objetivo: `ibm_fez` (en el Open Plan desde octubre de 2025). Alternativas: `ibm_kingston` y `ibm_marrakesh`.
3. Segunda simplificación, tras el piloto: el código debe parecer escrito por los autores y no cubrir todos los casos posibles. Se quitaron los `try/except` de imports, el registro `MCZ`, `DeviceNoise`, el *twirling*, `get_service`, `ensure_isa`, `to_native` y las referencias a este archivo (§) dentro del código. `FAKE_BACKEND` pasa a ser una variable global.

## Sincronización de la memoria

Cada vez que modifiques este `CLAUDE.md`, haz de inmediato `git pull`, `git commit` con el mensaje `Actualiza CLAUDE.md: <resumen>` y `git push`.
