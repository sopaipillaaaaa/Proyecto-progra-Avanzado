"""Ejemplo de simulación del sistema eléctrico de tres barras."""

from casos import crear_sistema_base
from visualizacion import generar_graficos_ieee


def main():
    """Ejecuta el caso base y exporta los gráficos del Notebook."""
    sistema = crear_sistema_base()
    resultado = sistema.simular_operacion("B1", estrategia="merito")
    print(f"Costo total: {resultado['costo_total']:.2f} $/h")
    print(f"Generación: {resultado['generacion_total']:.2f} MW")
    print(f"Demanda: {resultado['demanda_total']:.2f} MW")
    print("Despacho [MW]:", resultado["despacho"])
    print("\nBarra    Magnitud [p.u.]    Ángulo [°]")
    for barra, magnitud, angulo in zip(
        resultado["ids_barras"], resultado["magnitudes"], resultado["angulos"]
    ):
        print(f"{barra:5s} {magnitud:17.6f} {angulo:13.6f}")
    print("\nLínea    Flujo activo [MW]")
    for linea, potencia in zip(
        resultado["flujos"]["ids_lineas"], resultado["flujos"]["p_origen"]
    ):
        print(f"{linea:5s} {potencia:19.6f}")
    print(f"\nResiduo máximo YV - I: {resultado['error_maximo']:.3e} p.u.")
    carpeta = generar_graficos_ieee(resultado, mostrar=False)
    print("Gráficos guardados en:", carpeta.resolve())


if __name__ == "__main__":
    main()
