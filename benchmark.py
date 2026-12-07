"""Comparación reproducible del rendimiento de construcción de Ybus."""

from statistics import median
from timeit import repeat

import numpy as np

from sistema_potencia import Barra, LineaDeTransmision, SistemaPotencia
from visualizacion import graficar_rendimiento_ybus


def crear_red_benchmark(n, semilla=42):
    """Genera una red conexa y reproducible para el benchmark.

    Conecta barras separadas por uno, dos o tres índices. No
    incorpora cargas ni generadores.

    Args:
        n (int): Número de barras, al menos dos.
        semilla (int): Semilla para las reactancias aleatorias.

    Returns:
        tuple: SistemaPotencia y cantidad de líneas.

    Raises:
        ValueError: Si n es menor que dos.
    """
    if n < 2:
        raise ValueError("Se necesitan al menos dos barras.")

    rng = np.random.default_rng(semilla)

    red = SistemaPotencia(f"SEP_{n}")

    # Creación de barras
    barras = [
        Barra(f"B{i + 1}") for i in range(n)
    ]

    for barra in barras:
        red.agregar_elemento(barra)

    contador = 0

    # Creación de líneas de transmisión
    for salto in (1, 2, 3):
        for i in range(n - salto):
            contador += 1

            reactancia = float(
                rng.uniform(0.1, 0.5)
            )

            linea = LineaDeTransmision(
                f"L{contador}",
                barras[i],
                barras[i + salto],
                reactancia,
            )

            red.agregar_elemento(linea)

    return red, contador


def comparar_rendimiento_ybus(
    tamanos=(10, 50, 100, 250, 500, 1000),
):
    """Compara los tiempos de construcción de Ybus.

    Utiliza la mediana de siete grupos de cinco ejecuciones. No
    incluye el costo de crear los objetos ni generar gráficos.

    Args:
        tamanos (iterable): Cantidades de barras que se evaluarán.

    Returns:
        dict: Arreglos con barras, líneas, tiempos en ms y speedup.

    Raises:
        AssertionError: Si las matrices no son equivalentes.
    """
    resultados = {
        "barras": [],
        "lineas": [],
        "tiempo_tradicional": [],
        "tiempo_numpy": [],
        "speedup": [],
    }

    for n in tamanos:
        red, m = crear_red_benchmark(n)

        # Verifica la equivalencia de los algoritmos
        y_t, ids_t = (
            red.construir_matriz_admitancia_tradicional()
        )

        y_n, ids_n = (
            red.construir_matriz_admitancia()
        )

        assert ids_t == ids_n

        np.testing.assert_allclose(
            y_t,
            y_n,
            rtol=1e-12,
            atol=1e-12,
        )

        del y_t, y_n

        # Mediciones del método tradicional
        tiempos_t = repeat(
            red.construir_matriz_admitancia_tradicional,
            repeat=7,
            number=5,
        )

        # Mediciones del método vectorizado
        tiempos_n = repeat(
            red.construir_matriz_admitancia,
            repeat=7,
            number=5,
        )

        # Mediana del tiempo por ejecución
        tiempo_t = median(tiempos_t) / 5
        tiempo_n = median(tiempos_n) / 5

        speedup = tiempo_t / tiempo_n

        # Almacenamiento en milisegundos
        resultados["barras"].append(n)
        resultados["lineas"].append(m)

        resultados["tiempo_tradicional"].append(
            tiempo_t * 1000
        )

        resultados["tiempo_numpy"].append(
            tiempo_n * 1000
        )

        resultados["speedup"].append(speedup)

        print(
            f"Barras: {n:4d} | "
            f"Líneas: {m:4d} | "
            f"Tradicional: {tiempo_t * 1000:.4f} ms | "
            f"NumPy: {tiempo_n * 1000:.4f} ms | "
            f"Speedup: {speedup:.2f}x"
        )

    # Conversión de los resultados a arreglos NumPy
    return {
        clave: np.asarray(valor)
        for clave, valor in resultados.items()
    }


def main():
    """Ejecuta el benchmark y exporta las figuras de rendimiento."""
    resultados = comparar_rendimiento_ybus()
    carpeta = graficar_rendimiento_ybus(
        resultados, mostrar=False
    )
    print("Gráficos guardados en:", carpeta.resolve())


if __name__ == "__main__":
    main()
