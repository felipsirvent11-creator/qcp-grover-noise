# Guía para Claude: proyecto QC&P «Grover bajo ruido» (`QCP_project.ipynb`)

> **Para quién es este documento.** Para el Claude (Claude Code u otro asistente) que va a trabajar en este proyecto junto a uno de los cuatro autores. Explica qué hace el notebook, en qué estado está, qué contrato tiene cada función, cómo se conectan los experimentos, qué decisiones ya están tomadas y en qué puntos es fácil equivocarse.
> Léelo entero antes de tocar el notebook. Este archivo es el `CLAUDE.md` del repositorio, así que Claude Code lo carga automáticamente en cada sesión.

> **Versión fusionada (2 de diciembre de 2026).** Une el `CLAUDE.md` del repositorio con el `CLAUDE.md` de planificación de Adrián. Las contradicciones se han resuelto así (decisión de Adrián, 2 de diciembre): **todo el código va en el `.ipynb`**, el grupo es de **cuatro autores** y los **nombres y firmas de las funciones son los de la versión de Adrián** (§6). Lo que queda pendiente está en el §14.

> **Estructura del código.** Todo el código vive en el notebook: **no hay módulos `.py` aparte**. El repositorio tiene ahora mismo un paquete `qcp/` con la Parte I; hay que volver a pasar ese código a las celdas 8–22 y renombrar las funciones según el §6 (ver §14).

---

## 0. Resumen rápido

- **Título** *(de la versión de Adrián)*: *Beyond √N: How Topology, Oracle Decomposition and Error Mitigation Shift the Optimal Number of Grover Iterations — from Noisy Simulation to IBM Quantum Hardware*.
- **Qué es.** El proyecto final de la asignatura *Quantum Computing and Programming* (QC&P) del Máster en Información Cuántica, curso 2026–27. El tema es la optimización del algoritmo de Grover con ruido: cuántas iteraciones conviene ejecutar de verdad cuando hay ruido, y cómo cambian ese número la topología de qubits, la descomposición de la puerta multicontrolada Z (MCZ) y la mitigación de errores. Se trabaja con simulación y con hardware real de IBM.
- **En qué estado está (2 de diciembre de 2026).** El notebook es un **esqueleto completo**:
  - La teoría, las hipótesis, el diseño experimental y las referencias ya están escritos en markdown.
  - **Todas las funciones** tienen firma y docstring, pero su cuerpo es `raise NotImplementedError`.
  - Ninguna celda tiene salida. No existen `results/` ni `figures/` con datos.
  - `HARDWARE_DATA` (en el apéndice) está vacío.
  - Siguen en `TODO`: autores, fecha, abstract, las interpretaciones de E1 a E7, la discusión, las conclusiones y la sección «Use of AI».
- **Lo que hay que hacer.** Implementar las funciones de la Parte I (L1–L8) y las de los experimentos (E1–E7) **sin cambiar las firmas ni el esquema de columnas** salvo por un buen motivo. Después, ejecutar, interpretar y redactar.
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
2. **El token de IBM no se escribe nunca** en el notebook, en scripts ni en ningún archivo del proyecto. Se guarda una vez, fuera del notebook, con `QiskitRuntimeService.save_account(...)` (o en una variable de entorno), y `get_service()` lo carga.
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
- **Cuatro descomposiciones** (registro `MCZ: dict[str, Callable]`):

| Método | Herramienta de Qiskit | Ancillas | Ref. |
|---|---|---|---|
| `noancilla` | `MCXGate`, que el transpilador descompone automáticamente | 0 | [8] |
| `vchain` | `synth_mcx_n_clean_m15` (cadena de Toffolis con ancillas limpias) | crecen con $n$ (en principio $n_\text{ctrl}-2$) | [9] |
| `linear` | `synth_mcx_noaux_sp22` (profundidad lineal) | 0 | [10] |
| `approx` | descomposición aproximada (ampliación opcional) | 0 | Silva *et al.*, IEEE TCAD 2024 (verificar DOI) |

Los recuentos de puertas **no se toman de los artículos: se miden** tras compilar (E2). Las ancillas nunca se miden.

---

## 4. Mapa del notebook, celda a celda

| Celda | Tipo | Contenido |
|---|---|---|
| 0 | md | Título, motivación, pregunta, hipótesis H1–H4, escalera R0–R5, organización, cómo ejecutarlo |
| 1–4 | md/code | **Parte 0, configuración:** imports (2), versiones (3), *flags* y constantes (4) |
| 5 | md | Notación y convenciones (orden de bits, `cx`) |
| 6 | md | Índice de la Parte I (L1–L8) |
| 7–8 | md/code | **L1** Grover: teoría y funciones de circuito |
| 9–10 | md/code | **L2** Modelo analítico y sus funciones |
| 11–12 | md/code | **L3** Compilación y topologías |
| 13–14 | md/code | **L4** Modelos de ruido |
| 15–16 | md/code | **L5** Ejecución (exacta, con *shots*, hardware) |
| 17–18 | md/code | **L6** Supresión y mitigación (DD, *twirling*, corrección de lectura, ZNE) |
| 19–20 | md/code | **L7** Métricas |
| 21–22 | md/code | **L8** Guardado y gráficas |
| 23–24 | md/code | **Comprobaciones previas** (4 *asserts*) |
| 25 | md | **Parte II**: cómo se conectan los experimentos |
| 26–30 | | **E1** Grover ideal frente a teoría |
| 31–35 | | **E2** Coste de compilación |
| 36–40 | | **E3** Ruido despolarizante |
| 41–45 | | **E4** Ruido realista del dispositivo y compilación única de los circuitos de hardware |
| 46–50 | | **E5** Mitigación en simulación |
| 51–55 | | **E6** Hardware real de IBM |
| 56–60 | | **E7** Comparación modelo / simulación / hardware |
| 61 | md | Extensiones opcionales |
| 62–64 | md/code | **Parte III, síntesis:** tabla resumen y figura principal del póster |
| 65 | md | Discusión, conclusiones (TODO), **referencias [1]–[15]**, «Use of AI» (TODO) |
| 66–67 | md/code | **Apéndice:** `HARDWARE_DATA` (resultados de hardware guardados en el propio notebook) |

Cada experimento tiene siempre **cinco celdas**: pregunta → parámetros → ejecución → figura → interpretación. Respeta este patrón.

---

## 5. Configuración global (celda 4)

```python
SEED = 1234
SKELETON = True        # True: solo define funciones; las comprobaciones y los experimentos no se ejecutan
RUN_HARDWARE = False   # True: envía trabajos a IBM (consume QPU). NO lo cambies tú.
USE_CACHE = True       # si existe results/<name>.csv, lo carga en vez de recalcular
FAST_MODE = False      # tamaños pequeños para depurar
RESULTS_DIR = Path("results"); FIG_DIR = Path("figures")   # rutas relativas al directorio de trabajo
N_VALUES_SIM     = [2,3,4] if FAST_MODE else [2,3,4,5,6]     # n simulados
N_VALUES_COMPILE = [3,4,5] if FAST_MODE else [3,4,5,6,7,8]   # n que solo se compilan (E2)
SEEDS = [SEED + i for i in range(2 if FAST_MODE else 5)]     # semillas del transpilador
SHOTS_SIM = 4000; SHOTS_HW = 4000
TARGET_BACKEND = "ibm_fez"; FAKE_BACKEND_NAME = "FakeFez"   # Heron r2, 156 qubits; TODO: confirmar que está en el Open Plan
QPU_BUDGET_SECONDS = 600
```

Todas las celdas de ejecución están protegidas con `if not SKELETON:`. Para desarrollar, lo práctico es:
1. Implementar las funciones.
2. Poner `SKELETON = False` y `FAST_MODE = True`.
3. Ejecutar.
4. Volver a `FAST_MODE = False` para la ejecución final.

---

## 6. Contrato de cada función (Parte I)

Nombres y firmas de la versión de Adrián. Mantén **las firmas y el orden de los argumentos**: otras celdas dependen de ellos. Debajo de cada bloque hay notas de implementación (heredadas de la versión del repositorio, adaptadas a estos nombres).

### L1: circuitos (celda 8)

| Función | Contrato |
|---|---|
| `MCZ: dict[str, Callable]` | Registro con las claves `"noancilla"`, `"vchain"`, `"linear"` y `"approx"` (§3.4). `MCZ[m](n)` devuelve la MCZ sobre $n$ qubits: controles en $0..n-2$, objetivo en $n-1$, construida como `H(t)·MCX·H(t)`. Primero los $n$ qubits de datos y después las ancillas. |
| `oracle(n, marked, mcz="noancilla") -> QuantumCircuit` | X en los ceros de cada $w$, MCZ, X otra vez. Un bloque por estado marcado. |
| `diffuser(n, mcz="noancilla") -> QuantumCircuit` | `H X MCZ X H` sobre los $n$ qubits de datos. |
| `grover_circuit(n, marked, k, mcz="noancilla", measure=True) -> QuantumCircuit` | $H^{\otimes n}$ y luego $k$ veces (oráculo + difusor). Con `measure=True` mide **solo los n qubits de datos**: las ancillas no se miden. |

Notas:
- **Orden de bits (fuente número 1 de errores).** Qiskit numera los qubits desde la derecha: en `"011"`, el qubit 0 es el carácter **de la derecha**. En el oráculo, el qubit `i` corresponde a `w[n-1-i]`. Todos los estados marcados se escriben como cadenas de Qiskit.
- **Elección de estados marcados.** La versión del repositorio tenía `choose_marked(n, M, seed)`; en la de Adrián no está. Para E4/E6 conviene una elección determinista que cubra ambos extremos (por ejemplo `"0…01"`, uno intermedio y `"1…1"`), por la asimetría de lectura y el número de X del oráculo.
- **`vchain` con $n$ pequeño.** Para $n=2$ (MCZ = CZ) y $n=3$ (MCZ = CCZ) la V-chain no tiene sentido o la síntesis puede rechazar el caso. Haz que recurra a `noancilla` y documéntalo.
- **`linear`:** `synth_mcx_noaux_sp22` existe en Qiskit 2.6.2, junto con `synth_mcx_noaux_v24` y `synth_mcx_noaux_hp24`. Variantes con ancillas: `synth_mcx_n_dirty_i15`, `synth_mcx_1_clean_b95`, `synth_mcx_*_kg24` y `synth_mcx_gray_code`. Importa cada función de síntesis en su propio `try`, para que un fallo no deje otra sin definir.
- **`approx`** es una ampliación opcional: no bloquea nada si no da tiempo.
- Evita sombrear `oracle` con variables locales.

### L2: modelo analítico (celda 10)

| Función | Contrato |
|---|---|
| `p_ideal(n, M, k)` | `sin²((2k+1)θ)`, con `θ = arcsin(sqrt(M/N))`; `k` puede ser un `int` o un array |
| `k_ideal(n, M) -> int` | `round(π/(4θ) - 1/2)`. Versión robusta: comparar `p_ideal` en `floor` y `ceil` y quedarse con el mayor (evita el *banker's rounding*). |
| `fidelity_model(k, eps, G0, G_it, lam=0.0, D0=0, D_it=0)` | `exp(-eps·(G0 + k·G_it) - lam·(D0 + k·D_it))`. Con `lam = 0` es el modelo global del §3.3; el término de profundidad es la extensión. |
| `p_noisy_model(k, n, M, eps, G0, G_it, **kw)` | `F·P + (1-F)·M/N`, con `F = fidelity_model(k, eps, G0, G_it, **kw)`. **`k` va primero** (para `curve_fit`), mientras que en `p_ideal` va el último. No lo «arregles». |
| `k_star_model(n, M, eps, G0, G_it, k_max=None, **kw)` | `(k_star, P_max)` buscando en `k = 0..k_max` (por defecto `3·k_ideal`). |
| `expected_cost(k, P, G0, G_it)` | Coste esperado por solución en puertas: `C(k) = (G0 + k·G_it)/P`. |
| `k_cost_opt(n, M, eps, G0, G_it, **kw)` | El `k` que minimiza `expected_cost`; puede ser menor que el que maximiza $P$. |

Notas:
- **Fondo del modelo.** La versión de Adrián escribía $(1-F)/N$ y la del repositorio $(1-F)\,M/N$. Lo correcto, si un fallo deja el estado en $I/N$, es $(1-F)\,M/N$ (probabilidad de acertar al azar). Para $M=1$ coinciden.
- **Ajuste de ε.** La versión del repositorio tenía `fit_eps(k_values, P_values, n, M, G0, G_it) -> (eps, eps_err)` con `scipy.optimize.curve_fit` (`bounds=(0, np.inf)`, `sigma` si hay *shots*, error de `sqrt(diag(pcov))`). Adrián no la nombraba; se mantiene con ese nombre porque E3, E4 y E7 la necesitan.
- **Comprobación con QuTiP** (opcional, `HAS_QUTIP`): construir $O$ y $D$ como `Qobj` N×N, aplicar $(DO)^k|s\rangle$ y comparar con `p_ideal`. El índice de la cadena es `int(w, 2)`.
- **Utilidad de Grover:** dos criterios (§3.3): visibilidad a 3σ (`utility_margin`, L7) y coste (`expected_cost`).

### L3: compilación (celda 12)

| Función | Contrato |
|---|---|
| `TOPOLOGIES: dict[str, Callable[[int], CouplingMap \| Target]]` | Claves `"all2all"`, `"line"`, `"grid"`, `"heavyhex"` y `"fake_backend"`. Cada entrada recibe el número de qubits y devuelve el mapa de acoplamiento (o la `Target` del *fake backend*). |
| `compile_circuit(qc, topology, opt_level, seed, initial_layout=None) -> tuple[QuantumCircuit, dict]` | `generate_preset_pass_manager(...)`. Las métricas son `cx` (puertas de dos qubits nativas), `depth`, `depth_2q`, `swaps`, `n_physical` y `compile_time`. |
| `circuit_metrics(qc) -> dict` | Las mismas métricas para un circuito ya compilado. |
| `best_layout_from_calibration(backend, n) -> list[int]` | Mejor cadena de $n$ qubits físicos según la calibración (error de 2 qubits y de lectura). |

Notas:
- **Base nativa** para las topologías abstractas: `["cz", "rz", "sx", "x"]` (tipo Heron). Para `fake_backend`, pasa `backend=` en vez de `coupling_map` y `basis_gates`.
- **Contar puertas de dos qubits:** excluye `barrier` y `delay`. Una barrera sobre exactamente 2 qubits contaría como puerta, y ZNE añade barreras.
- **`from_heavy_hex(d)`** necesita `d` impar y tiene $(5d^2-2d-1)/2$ qubits: 19 con `d=3`, 57 con `d=5`.
- **`G_it` y `G0`.** Compila para k=1 y k=2: `G_it = G(2) - G(1)`, `G0 = G(1) - G_it`, y comprueba con k=3 que $G(k)$ es lineal. **`swaps`** se estima como `(cx_topología - cx_all2all)/3`.
- **SABRE** es aleatorio: compila con varias semillas (`SEEDS`) y da media ± desviación típica.
- La descomposición por defecto de `MCXGate` cambia entre versiones de Qiskit: por eso se imprimen las versiones.

### L4: ruido (celda 14)

Registro `NOISE_MODELS` y `make_noise(kind, **params) -> NoiseModel | None`:
- `"ideal"` → `None`.
- `"depol"` (`eps`) → `depolarizing_error(eps, 2)` en las puertas de 2 qubits y `depolarizing_error(eps/10, 1)` en las de 1 qubit.
- `"depol_readout"` (`eps`, `p_readout`) → lo anterior más `ReadoutError([[1-p, p], [p, 1-p]])` en todos los qubits.
- `"thermal"` → relajación T1/T2 con duraciones de puerta.
- `"calibrated"` (`thermal=True|False`) → `NoiseModel.from_backend(fake_backend, thermal_relaxation=thermal)`.

### L5: ejecución (celda 16)

| Función | Contrato |
|---|---|
| `run_exact(qc, noise) -> dict[str, float]` | Probabilidades exactas de los **qubits de datos**. Sin ruido, `Statevector`; con ruido, `AerSimulator(method="density_matrix")`. |
| `run_sampler(qc, noise, shots, seed) -> dict[str, int]` | `AerSimulator(noise_model=noise, seed_simulator=seed)`. |
| `run_hardware(circuits, backend_name, shots, options) -> list[dict]` | Solo si `RUN_HARDWARE`. `Batch` + `SamplerV2(mode=batch)`, porque **el Open Plan no incluye sesiones**. `options` activa DD (`dynamical_decoupling.enable`, `sequence_type="XY4"`) y *twirling* (`twirling.enable_gates`). Devuelve `{'counts', 'job_id', 'backend', 'date', 'layout', 'shots'}` por circuito. |
| `snapshot_calibration(backend, qubits) -> dict` | T1, T2, errores de puerta y de lectura de los qubits usados, en el momento de la ejecución. |

El servicio se carga con `QiskitRuntimeService()` desde la cuenta guardada: nunca con el token en el código.

### L6: mitigación (celda 18)

`MITIGATIONS = ["none", "readout", "dd", "zne", "dd+readout", "all"]`

*Transformaciones del circuito:*

| Función | Contrato |
|---|---|
| `apply_dd(qc, backend, sequence="XY4")` | `ALAPScheduleAnalysis(target=...)` + `PadDynamicalDecoupling(target=..., dd_sequence=[X, Y, X, Y])` |
| `apply_twirling(qc, n_randomizations, seed)` | Lista de circuitos con *twirling* de Pauli en las puertas de 2 qubits |
| `fold_gates(qc, scale)` | Plegado para ZNE: $U\to U(U^\dagger U)^m$ con `scale = 2m+1` (1, 3, 5) y barreras entre bloques |

*Correcciones de datos:*

| Función | Contrato |
|---|---|
| `readout_calibration(backend_or_noise, qubits)` | Una matriz 2×2 por qubit a partir de dos circuitos (todo $|0\rangle$ y todo $|1\rangle$) sobre **los mismos qubits físicos** |
| `mitigate_readout(counts, cal)` | $A_\text{tot}=A_{n-1}\otimes\cdots\otimes A_0$; resuelve $A_\text{tot}\,p_\text{true}=p_\text{meas}$, recorta negativos y renormaliza |
| `zne_extrapolate(scales, values, method="linear"\|"exponential")` | Ajuste lineal $a+bc$ o exponencial $M/N+A\,e^{-\gamma c}$, evaluado en $c=0$ |

**Argumento clave de H4.** La lectura transforma $P$ como $P_\text{meas}=aP+b$, con $a$ y $b$ independientes de $k$: cambia la altura de la curva, **no** la posición del máximo. Si la corrección de lectura mueve $k^\ast$, es que los errores no son uniformes, y eso es un resultado.

### L7: métricas (celda 20)

| Función | Contrato |
|---|---|
| `success_prob(counts_or_probs, marked) -> float` | Suma de los estados marcados; normaliza si recibe *counts* |
| `binom_err(P, shots)` | $\sqrt{P(1-P)/S}$; 0 si `shots == 0` |
| `k_opt_from_curve(df) -> int` | El `k` del máximo de `P` en el DataFrame de una curva |
| `sso(p, q)` | $\left(\sum_x\sqrt{p_xq_x}\right)^2$, como en AbuGhanem 2025 |
| `tvd(p, q)` | $\tfrac12\sum_x|p_x-q_x|$ |
| `hellinger(p, q)` | Distancia de Hellinger, $\sqrt{1-\sum_x\sqrt{p_xq_x}}$ |
| `utility_margin(P, n, shots)` | Si el estado objetivo es el modo de la distribución con un margen de 3σ |

`sso`, `tvd` y `hellinger` reciben diccionarios con claves posiblemente distintas: usa la unión de claves, con 0 por defecto.

### L8: infraestructura (celda 22)

| Función | Contrato |
|---|---|
| `@dataclass(frozen=True) class Spec` | `n, marked, k, mcz, topology, opt_level, seed, noise, noise_params, mitigation, shots, backend` |
| `spec_hash(spec) -> str` | Hash estable de la especificación |
| `cached(fn)` | Decorador que guarda y lee resultados en `RESULTS_DIR` con `spec_hash` como clave. **Solo es un acelerador**: si falta, se recalcula |
| `expand_grid(**axes) -> list[Spec]` | Producto cartesiano de los ejes |
| `sweep(specs, runner) -> pd.DataFrame` | Ejecuta `runner` en cada `Spec` (con caché) y devuelve el DataFrame ordenado |
| `set_plot_style()`, `savefig(fig, name)` | Estilo común (paleta apta para daltónicos) y exportación a `figures/<name>.pdf`. Las funciones `plot_*` **devuelven la figura** |

**Esquema común de columnas** (una fila por spec y k; usa solo las que apliquen):

`n, M, marked, k, mcz, topology, opt_level, seed, noise, eps, mitigation, shots, P, P_err, cx, depth, swaps, backend`

Notas:
- `marked` es una lista: guárdala plana (por ejemplo `"101|011"`) para que el CSV se pueda leer sin parsear.
- Si cambias código o parámetros, borra la caché del experimento afectado: si no, `cached` devolverá datos antiguos.

---

## 7. Comprobaciones previas (celda 24)

Tienen que pasar antes de confiar en cualquier resultado:

1. `MCZ[m](n)` es equivalente a la MCZ ideal para `noancilla`, `linear` y `approx` (este último, hasta la tolerancia de la aproximación) con n = 2–5 (`Operator(...).equiv(...)`).
   - **Pendiente:** para `vchain`, comparar solo en el subespacio con las ancillas en $|0\rangle$. Por ejemplo, aplica el circuito sobre `Statevector` con ancillas en $|0\rangle$ para cada estado de la base de datos, y comprueba que el resultado coincide y que las ancillas vuelven a $|0\rangle$.
2. La simulación ideal reproduce $\sin^2((2k+1)\theta)$ hasta $10^{-9}$ para n = 2–5 y k = 0..2·k_ideal, y coincide con QuTiP.
3. Compilar no cambia el operador: `Operator.from_circuit(qc_line).equiv(Operator(qc))`. Funciona porque la línea tiene exactamente $n$ qubits. **No intentes esta comprobación con `heavyhex` o `fake_backend`**: el circuito compilado tiene 19 o 156 qubits y la matriz no cabe en memoria.
4. Límites del modelo: con `eps=0` da la $P$ ideal, y con `eps` muy grande da $M/N$.

---

## 8. Experimentos (Parte II) y flujo de datos

```
E1 (R0) ── valida los circuitos y la teoría
E2 ── compila MCZ × topología × opt_level × semillas ──► slopes_E2 (G0, G_it) ──► BEST_CONFIGS
                                                              │
E3 (R1) ◄─────────────────────────────────────────────────────┘ ruido despolarizante, ajuste de ε, Δk/k frente a E
E4 (R2) ── build_hw_circuits() → HW_CIRCUITS (compilados UNA vez para FakeFez) ──► predicción de P(k), k*_pred
   │
   ├──► E5 (R3) mitigación sobre HW_CIRCUITS ──► HW_MITIGATIONS
   └──► E6 (R4/R5) hardware: los mismos HW_CIRCUITS (o HARDWARE_DATA si RUN_HARDWARE=False)
                         │
E7 ◄── compare_sim_hw(df_E4, df_E6): dP, SSO, TVD, dk*
Parte III ◄── summary_table() + plot_main_figure(4)
```

| Exp. | Parámetros | Resultado (columnas) | Caché | Figuras |
|---|---|---|---|---|
| **E1** | n ∈ `N_VALUES_SIM`, M ∈ {1, 2} (se omite M = N/2), k = 0..3·k_ideal | `n, M, k, P_theory, P_exact, P_shots, P_err` | `E1_ideal` | `E1_ideal`: un panel por n; teoría como línea, valores exactos como puntos, *shots* con barras de error, k_ideal marcado |
| **E2** | n = 3–8, k ∈ {1, 2, 3}, 3–4 descomposiciones × 5 topologías × opt ∈ {0, 1, 3} × 5 semillas (≈ 4000 compilaciones) | `n, k, mcz, topology, opt_level, seed, cx, depth, swaps, n_physical, compile_time`. G0 y G_it (media ± std). `best_configs` → `mcz` y opt_level con menor G_it por (n, topología) | `E2_compilation` | `E2_compilation`: G_it frente a n, un panel por topología |
| **E3** | ε ∈ {1e-4, 3e-4, 1e-3, 3e-3, 1e-2}, k = 0..2·k_ideal, probabilidades exactas (`E3_SHOTS = 0`) | `n, M, k, mcz, topology, opt_level, eps, P, cx, depth` | `E3_depolarising` | `E3_curves`: P(k) por ε con el modelo en discontinua. `E3_shift`: Δk/k_ideal frente a E con la recta 2E/π² |
| **E4** | n = 2–5, 3 estados marcados por n, k = 0..k_ideal+1, `thermal ∈ {False, True}` | `n, marked, k, noise, P_exact, P_shots, P_err, cx, depth` (+ `HW_CIRCUITS` en memoria) | `E4_calibrated` | `E4_calibrated` |
| **E5** | todas las `MITIGATIONS`, ZNE con factores {1, 3, 5} y ajustes {lineal, exponencial}, varias semillas | `n, marked, k, mitigation, seed, P, P_err, n_circuits, shots_total` | `E5_mitigation` | `E5_mitigation`: P(k) por técnica, más barras de ΔP_max y Δk* |
| **E6** | piloto: n ∈ {2, 3}, k ∈ {0, k_ideal}. Principal: n ∈ {3, 4, 5}, k ∈ {0, k*_pred, k_ideal, k_ideal+1}, 2 estados marcados, `HW_MITIGATIONS` | `n, marked, k, mitigation, P, P_err, backend, job_id, date` | `E6_hardware` | `E6_hardware` |
| **E7** | métricas `dP, sso, tvd, dk_star` | tabla de comparación | (no se cachea) | `E7_comparison`: predicho frente a medido con la recta y = x; SSO/TVD frente a n |

En E6, `"k_ideal"`, `"k_star_pred"`, etc. son **marcadores en texto**: `run_E6` debe resolverlos a enteros para cada n, con `k_ideal()` y el $k^\ast$ predicho en E4. `HW_MITIGATIONS = ["none", "dd+readout"]` es provisional y hay que actualizarlo con los resultados de E5.

**Pequeña incoherencia del diseño.** El texto de E3 dice «la mejor y la peor configuración de E2 para cada topología», pero la llamada es `run_E3(BEST_CONFIGS)`, que solo tiene las mejores. Habría que añadir una tabla `WORST_CONFIGS`, o pasar las dos.

---

## 9. Riesgos técnicos y trampas (lee esto antes de implementar)

Ordenados por gravedad. Los marcados con ⚠️ son comportamientos internos de Qiskit o Aer que no he probado en ejecución: **verifícalos en vuestra versión** antes de basar conclusiones en ellos.

**Entorno de referencia:** venv `C:\Users\ADRIAN\venvs\qcp` (kernel de Jupyter «Python (qcp)»), con Python 3.13, qiskit 2.6.2, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1 (incluye `FakeFez`) y qutip 5.3.1.

1. **`run_exact` sobre circuitos compilados.**
   - Un circuito compilado para `FakeFez` tiene **156 qubits**, y uno para `heavyhex` tiene 19 o más. Una matriz densidad de 156 qubits es imposible de simular. Hay que trabajar solo con los qubits **activos**: elimina los qubits sin operaciones (Aer tiene *truncation* activado por defecto ⚠️; compruébalo) o remapea el circuito a sus qubits activos.
   - Además, el routing puede usar qubits extra como intermediarios.
   - Para quedarse con los **qubits de datos** tras compilar hace falta la disposición final: `qc_compiled.layout.final_index_layout()` da el qubit físico de cada qubit virtual al final del circuito. Con medidas incluidas antes de compilar, los bits clásicos ya resuelven esto solos.
2. **El error de lectura no aparece en las probabilidades exactas.** En Aer, el `ReadoutError` actúa sobre las instrucciones `measure`. Las probabilidades guardadas del estado (`save_probabilities`, matriz densidad) **no lo incluyen**.
   - Consecuencia: con `depol_readout` y `calibrated`, `P_exact ≠ P_shots` de forma sistemática.
   - Solución: o se aplican las matrices de lectura analíticamente sobre las probabilidades exactas ($p\to A_\text{tot}p$), o se documenta que `P_exact` excluye la lectura. Decidid una opción y aplicadla de forma coherente.
3. **El ruido en reposo (T1/T2 de los qubits que esperan) solo se simula si el circuito está planificado.** ⚠️ `NoiseModel.from_backend(..., thermal_relaxation=True)` aplica relajación en las puertas y, según tengo entendido, en las instrucciones `delay` mediante un pase interno. Un circuito sin planificar no tiene `delay`, así que **no sufre decoherencia en reposo**.
   - Si en E4 queréis medir «cuánto pesa T1/T2», planificad los circuitos (`ALAPScheduleAnalysis` + `PadDelay` con la `target` del backend) antes de simular.
   - En E5, comparad DD frente a «sin DD» con ambos circuitos planificados, para que la comparación sea justa.
4. **DD en simulación casi seguro que no ayuda.** El modelo de Aer es markoviano (T1/T2 como canales independientes del tiempo): un eco no puede revertir ese desfase. DD funciona contra ruido de baja frecuencia y contra el *crosstalk* ZZ, y **ninguno de los dos está en el simulador**. Lo esperable en E5 es ΔP ≈ 0, o una ligera pérdida por los errores de las propias puertas X/Y. **Es un resultado físico, no un error de código**, y hay que discutirlo así: el efecto de DD solo puede verse en hardware (E6). L6.1 ya anticipa que se comprobará en E5.
5. **⚠️ DD con XY4 en una `target` Heron.** `Y` no es nativa (`cz, rz, sx, x`). Comprobad que `PadDynamicalDecoupling` realmente inserta los pulsos, contando `x`/`y` antes y después; algunas versiones omiten en silencio los qubits donde la secuencia no está soportada. Alternativas: secuencia `[XGate(), XGate()]`, o traducir después a la base. En hardware, el Sampler se encarga solo (`sequence_type="XY4"`).
6. **ZNE: `inverse()` genera `sxdg`, que no es nativa.** Al plegar un circuito compilado, $U^\dagger$ contiene `sxdg` y `rz(-θ)`.
   - En **hardware**, el circuito se rechaza porque no es ISA.
   - En **simulación**, el `NoiseModel` de `FakeFez` no define ruido para `sxdg`: esas puertas serían ideales y **el ruido no se multiplicaría por 3 o 5**, de modo que la extrapolación quedaría sesgada.
   - Solución: después de plegar, traducid solo la base (un `BasisTranslator` o `sxdg = RZ(π)·SX·RZ(π)` salvo fase global) **sin reoptimizar** y manteniendo las barreras. Las medidas finales hay que quitarlas antes de plegar y volver a añadirlas después.
7. **La calibración de lectura tiene que usar los mismos qubits físicos** que el circuito medido. Con `FakeFez`, el error de lectura cambia de un qubit a otro. Si los circuitos de calibración (todo 0 y todo 1) se compilan con otra disposición, la corrección es incorrecta. Fijad `initial_layout` a la disposición final de los qubits de datos.
8. **Comparar el ε ajustado con el de entrada o con el de IBM.**
   - `depolarizing_error(p, 2)` de Aer reemplaza el estado de **2 qubits** por $I/4$, no el registro entero por $I/N$ como supone el modelo L2. Además, con probabilidad $1/16$ el «fallo» deja el estado igual. Por tanto, en E3 el ε ajustado no coincidirá exactamente con el de entrada. Esperad una desviación de orden 10–30 % y discutidla: es una limitación del modelo global. El ε ajustado también absorbe el ruido de 1 qubit (ε/10).
   - Para E7, IBM publica **infidelidad media de puerta** (EPG). Para un canal despolarizante de 2 qubits con parámetro $p$, $r = 3p/4$. Haced explícita la conversión al comparar.
9. **G0 y G_it de los circuitos de hardware** se miden sobre `HW_CIRCUITS`, compilados para `FakeFez`, **no** sobre las topologías abstractas de E2. Si no, `fit_eps` en E4, E6 y E7 usa los recuentos equivocados.
10. **La caché puede devolver datos obsoletos.** Con `USE_CACHE = True`, si cambias código o parámetros se seguirá cargando el CSV antiguo: borra `results/<name>.csv` del experimento afectado.
    - Las listas (`marked`) se guardan en CSV como el texto `"['101']"`. Usad una representación plana, por ejemplo `"101|011"`, o parseadlas al cargar.
11. **`HW_CIRCUITS` no se guarda en caché**: se recompila en cada ejecución. Con la misma versión y la misma semilla debería salir lo mismo, pero para garantizar que la simulación y el hardware usan **exactamente** los mismos circuitos, serializadlos con `qiskit.qpy` (por ejemplo en `results/hw_circuits.qpy`) en cuanto se envíen a IBM, y cargadlos de ahí.
12. **Memoria de la matriz densidad:** $16\cdot4^q$ bytes. 10 qubits ≈ 17 MB, 12 ≈ 270 MB, 13 ≈ 1 GB y 14 ≈ 4 GB. `vchain` con n = 6 ya son 9 qubits de datos más ancillas, y el routing puede añadir más. Para E3 y E4, limitad n o pasad a *shots*.
13. **Tiempo de E2.** Unas 4000 transpilaciones, algunas con `optimization_level=3` y n = 8. Puede tardar decenas de minutos. Por eso existe la caché; con `FAST_MODE` se reduce mucho.
14. **Cuota de QPU.**
    - Antes de enviar, contad circuitos × *shots*. El piloto sirve también para **medir el tiempo real de QPU por circuito** (consultad el uso del trabajo en el objeto `job`), y con ese dato decidir el tamaño de la ejecución principal.
    - El *twirling* multiplica las aleatorizaciones.
    - Los circuitos de calibración de lectura van en el mismo `Batch`.
    - No se reenvía nada que ya esté en `HARDWARE_DATA`.
15. **Registro obligatorio de cada ejecución de hardware**, en `HARDWARE_DATA` del apéndice: backend, fecha, job IDs, disposición física, *shots*, *counts* (solo de los qubits de datos, en orden de Qiskit) y calibración (T1, T2, error de 2 qubits y error de lectura de esos qubits). El token nunca se guarda ahí.

---

## 10. Orden de implementación recomendado

1. **L2** (funciones puras de numpy; se prueban con la tabla del §3.2) y **L7** (métricas).
2. **L1**: circuitos. Primero `noancilla`, después `linear` (tras verificar el nombre de la función), luego `vchain` y, si da tiempo, `approx`.
3. **L5**, solo `run_exact` y `run_sampler`. Ejecutar **las comprobaciones 1, 2 y 4**.
4. **L3**: compilación. Comprobación 3.
5. **L8**: `Spec`, `cached`, `expand_grid`, `sweep` y estilo de figuras.
6. **E1** → **E2** → **E3**, con `FAST_MODE = True`, y después completos.
7. **L4** `calibrated` + **E4**: `HW_CIRCUITS`, planificación y predicción.
8. **L6** + **E5**.
9. **L5** de hardware + **E6**. Lo ejecutan los autores: preparad las celdas, contad el presupuesto y dejad `RUN_HARDWARE = False`.
10. **E7**, la Parte III, las interpretaciones (`TODO`), la discusión, las conclusiones (una línea por hipótesis con su número clave), el abstract (~150 palabras) y «Use of AI».

Después de cada paso, el notebook debe seguir ejecutándose de arriba abajo con `SKELETON = True`.

---

## 11. Convenciones de estilo del código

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

Todas las numeradas tienen DOI en la celda 65. Si cambia la función de síntesis de `linear` (ver §6, L1), revisa que [10] sigue siendo la cita correcta.

---

## 13. Trabajo en grupo (cuatro autores)

- El proyecto está en un repositorio git en GitHub. Las instrucciones de instalación están en `README.md`; después de clonar hay que ejecutar `python tools/setup_git.py` una vez.
- Ese script activa un filtro de git (`tools/strip_notebook_outputs.py`) que **quita las salidas del notebook al hacer commit**: el repositorio solo guarda código y texto, y la copia local conserva las salidas. Con cuatro personas en un único `.ipynb` esto es imprescindible.
- **Un único notebook entre cuatro** se fusiona mal. Para evitar conflictos:
  - Cada autor es dueño de bloques concretos (por ejemplo, uno por persona: L1–L2, L3–L4, L5–L6, L7–L8 + Parte III, y los experimentos repartidos). Nadie edita celdas de otro sin avisar.
  - Una rama por tarea (`git switch -c e3-depol`) y Pull Request a `main`; fusionad a menudo.
  - Instalad `nbdime` (`nbdime config-git --enable`) para ver y resolver diferencias de notebooks celda a celda.
- Flujo: `git pull` → trabajar → commit → `git pull` → `git push`. Commits pequeños y frecuentes.
- Si cambias una firma, una columna del esquema o una constante de la celda 4, **avisa explícitamente**: los experimentos de los demás dependen de ellas.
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

**Tareas en el repositorio que se derivan de estas decisiones:**
- Pasar el código de `qcp/*.py` a las celdas 8–22, quitar `%autoreload` y borrar el paquete `qcp/`.
- Renombrar en el notebook las funciones y columnas según el §6.
- Actualizar `README.md`, que todavía describe `qcp/` y habla de dos autores.

## Sincronización de la memoria

Cada vez que modifiques este `CLAUDE.md`, haz de inmediato `git pull`, `git commit` con el mensaje `Actualiza CLAUDE.md: <resumen>` y `git push`.
