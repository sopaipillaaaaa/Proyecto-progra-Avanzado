"""Generación y exportación de gráficos del simulador."""

from pathlib import Path

import matplotlib.pyplot as plt


def finalizar_grafico(fig, ax, caption, ruta, mostrar):
    """Aplica el formato IEEE de la pauta y exporta una figura.

    Guarda PDF vectorial y PNG a 300 dpi, y cierra la figura.

    Args:
        fig (Figure): Figura de Matplotlib.
        ax (Axes): Ejes donde se dibujan los datos.
        caption (str): Texto inferior descriptivo.
        ruta (Path): Ruta base sin extensión.
        mostrar (bool): Si True, muestra la figura.
    """
    # Configuración de la grilla
    ax.set_axisbelow(True)
    ax.grid(
        True,
        linestyle="--",
        linewidth=0.5,
        alpha=0.6,
    )

    # Ajuste del espacio disponible para el gráfico
    fig.tight_layout(rect=(0, 0.14, 1, 1))

    # Caption inferior
    fig.text(
        0.5,
        0.035,
        caption,
        ha="center",
        va="bottom",
        fontsize=9,
    )

    # Exportación en formato PDF
    fig.savefig(
        ruta.with_suffix(".pdf"),
        bbox_inches="tight",
    )

    # Exportación en formato PNG
    fig.savefig(
        ruta.with_suffix(".png"),
        dpi=300,
        bbox_inches="tight",
    )

    # Visualización del gráfico
    if mostrar:
        plt.show()

    # Liberación de recursos
    plt.close(fig)


def generar_graficos_ieee(
    resultado,
    carpeta="graficos",
    mostrar=True,
):
    """Genera y exporta las cuatro figuras de operación.

    Args:
        resultado (dict): Resultados de simular_operacion.
        carpeta (str o Path): Directorio de exportación.
        mostrar (bool): Si True, muestra las figuras.

    Returns:
        Path: Directorio donde se guardaron las figuras.
    """
    # Creación de la carpeta de salida
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)

    # Extracción de los resultados
    ids_barras = resultado["ids_barras"]
    magnitudes = resultado["magnitudes"]
    angulos = resultado["angulos"]

    # ------------------------------------------------
    # Figura 1: Perfil de magnitudes de voltaje
    # ------------------------------------------------

    fig, ax = plt.subplots(figsize=(6.4, 4))

    ax.plot(
        ids_barras,
        magnitudes,
        marker="o",
        color="tab:blue",
        label="Voltaje calculado",
    )

    ax.axhline(
        1.0,
        color="0.35",
        linestyle="--",
        label="Voltaje nominal",
    )

    ax.set_xlabel("Barra del sistema")
    ax.set_ylabel("Magnitud de voltaje [p.u.]")
    ax.legend(loc="best")

    finalizar_grafico(
        fig,
        ax,
        "Fig. 1. Perfil de magnitudes de voltaje.",
        carpeta / "perfil_voltajes",
        mostrar,
    )

    # ------------------------------------------------
    # Figura 2: Perfil de ángulos de fase
    # ------------------------------------------------

    fig, ax = plt.subplots(figsize=(6.4, 4))

    ax.plot(
        ids_barras,
        angulos,
        marker="s",
        color="tab:green",
    )

    ax.set_xlabel("Barra del sistema")
    ax.set_ylabel("Ángulo de fase [°]")

    finalizar_grafico(
        fig,
        ax,
        "Fig. 2. Perfil de ángulos de fase.",
        carpeta / "perfil_angulos",
        mostrar,
    )

    # ------------------------------------------------
    # Figura 3: Despacho económico
    # ------------------------------------------------

    despacho = resultado["despacho"]

    ids_generadores = list(despacho)
    potencias = list(despacho.values())

    fig, ax = plt.subplots(figsize=(6.4, 4))

    ax.bar(
        ids_generadores,
        potencias,
        color="tab:blue",
        edgecolor="0.2",
    )

    ax.set_xlabel("Generador")
    ax.set_ylabel("Potencia despachada [MW]")

    finalizar_grafico(
        fig,
        ax,
        "Fig. 3. Distribución del despacho económico.",
        carpeta / "despacho_economico",
        mostrar,
    )

    # ------------------------------------------------
    # Figura 4: Flujos de potencia activa
    # ------------------------------------------------

    flujos = resultado["flujos"]

    ids_lineas = flujos["ids_lineas"]
    potencias_lineas = flujos["p_origen"]

    fig, ax = plt.subplots(figsize=(6.4, 4))

    ax.bar(
        ids_lineas,
        potencias_lineas,
        color="tab:green",
        edgecolor="0.2",
    )

    ax.axhline(
        0,
        color="0.2",
        linewidth=0.8,
    )

    ax.set_xlabel("Línea de transmisión")
    ax.set_ylabel("Flujo activo [MW]")

    finalizar_grafico(
        fig,
        ax,
        "Fig. 4. Flujo activo según orientación de las líneas.",
        carpeta / "flujos_activos",
        mostrar,
    )

    return carpeta


def graficar_rendimiento_ybus(
    resultados,
    carpeta="graficos_rendimiento",
    mostrar=True,
):
    """Exporta las figuras de tiempos y factor de aceleración.

    Args:
        resultados (dict): Mediciones de comparar_rendimiento_ybus.
        carpeta (str o Path): Directorio de exportación.
        mostrar (bool): Si True, muestra las figuras.

    Returns:
        Path: Directorio donde se guardaron las figuras.
    """
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)

    barras = resultados["barras"]
    tradicional = resultados["tiempo_tradicional"]
    numpy = resultados["tiempo_numpy"]
    speedup = resultados["speedup"]

    # Figura 5: Comparación de tiempos
    fig, ax = plt.subplots(figsize=(6.4, 4))

    ax.plot(
        barras,
        tradicional,
        marker="o",
        color="tab:blue",
        label="Python tradicional",
    )

    ax.plot(
        barras,
        numpy,
        marker="s",
        linestyle="--",
        color="tab:green",
        label="NumPy vectorizado",
    )

    ax.set_xlabel("Cantidad de barras")
    ax.set_ylabel("Tiempo de ejecución [ms]")
    ax.legend(loc="best")

    finalizar_grafico(
        fig,
        ax,
        "Fig. 5. Tiempos de construcción de Ybus.",
        carpeta / "comparacion_tiempos",
        mostrar,
    )

    # Figura 6: Factor de aceleración
    fig, ax = plt.subplots(figsize=(6.4, 4))

    ax.plot(
        barras,
        speedup,
        marker="o",
        color="tab:green",
        label="Factor de aceleración",
    )

    ax.axhline(
        1.0,
        color="0.35",
        linestyle="--",
        label="Igual rendimiento",
    )

    ax.set_xlabel("Cantidad de barras")
    ax.set_ylabel("Speedup [adimensional]")
    ax.legend(loc="best")

    finalizar_grafico(
        fig,
        ax,
        "Fig. 6. Factor de aceleración de NumPy.",
        carpeta / "speedup_ybus",
        mostrar,
    )

    return carpeta
