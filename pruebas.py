"""Pruebas independientes de funcionamiento y robustez."""

import numpy as np

from casos import crear_sistema_base, crear_sistema_minimos
from sistema_potencia import Barra, Carga, Generador


def esperar_error(accion, mensaje):
    """Comprueba que una acción produzca el ValueError esperado.

    Args:
        accion (callable): Operación que se espera que falle.
        mensaje (str): Fragmento esperado del mensaje de error.

    Raises:
        AssertionError: Si no aparece el ValueError esperado.
    """
    try:
        accion()
    except ValueError as error:
        assert mensaje in str(error), str(error)
    else:
        raise AssertionError(f"No se detectó: {mensaje}")


def ejecutar_pruebas():
    """Ejecuta todas las comprobaciones del Notebook definitivo."""
    sistema = crear_sistema_base()
    sistema.simular_operacion("B1")

    # 1. Verificación numérica del caso base
    red = crear_sistema_base()
    r = red.simular_operacion("B1")
    y_bus, ids_y = red.construir_matriz_admitancia()
    y_trad, ids_t = red.construir_matriz_admitancia_tradicional()
    i_bus, ids_i = red.construir_vector_corrientes()
    y_red, i_red, ids_u = red.construir_sistema_reducido("B1")
    assert ids_y == ids_t == ids_i == r["ids_barras"]
    assert ids_y == ["B1", "B2", "B3"]
    assert ids_u == ["B2", "B3"]
    np.testing.assert_allclose(y_bus, y_trad, atol=1e-12)
    np.testing.assert_allclose(y_bus, y_bus.T, atol=1e-12)
    np.testing.assert_allclose(y_bus.sum(axis=1), 0, atol=1e-12)
    np.testing.assert_allclose(
        y_bus, 1j * np.array([[-7.5, 5, 2.5], [5, -9, 4], [2.5, 4, -6.5]])
    )
    np.testing.assert_allclose(i_bus, [0.7, -0.1, -0.6])
    np.testing.assert_allclose(y_red, 1j * np.array([[-9, 4], [4, -6.5]]))
    np.testing.assert_allclose(i_red, [-0.1 - 5j, -0.6 - 2.5j])
    np.testing.assert_allclose(y_bus @ r["voltajes"], i_bus, atol=1e-9)
    np.testing.assert_allclose(r["voltajes"][0], 1 + 0j)
    np.testing.assert_allclose(r["flujos"]["perdidas_activas"], 0, atol=1e-9)
    np.testing.assert_allclose(
        r["flujos"]["p_origen"], [610 / 17, 580 / 17, 440 / 17]
    )
    assert np.isclose(r["costo_total"], 1100)
    assert r["despacho"] == {"G1": 70, "G2": 20}
    print("OK: Ybus, corrientes, reducción, despacho y flujo de red.")

    # 2. Estrategias y barra de referencia alternativa
    for estrategia in ("greedy", "mejorado"):
        r_alt = red.simular_operacion("B2", estrategia=estrategia)
        assert np.isclose(r_alt["costo_total"], 1100)
        assert np.isclose(r_alt["voltajes"][1], 1 + 0j)
        assert r_alt["error_maximo"] < 1e-9
    print("OK: estrategias y referencia alternativa.")

    # Mínimos técnicos positivos: la búsqueda local mejora a Greedy.
    red = crear_sistema_minimos()
    for estrategia, costo in (("greedy", 580), ("mejorado", 550)):
        r_min = red.simular_operacion("B1", estrategia=estrategia)
        assert np.isclose(r_min["costo_total"], costo)
    print("OK: mínimos técnicos positivos y mejora mediante búsqueda local.")

    # 3. Demanda nula, alta y máxima (red independiente por caso)
    for demanda_c2, demanda_c3, costo in (
        (0, 0, 0), (30, 80, 1500), (30, 90, 1700)
    ):
        red = crear_sistema_base()
        red.buscar_elemento("C2").set_potencia_demandada(demanda_c2)
        red.buscar_elemento("C3").set_potencia_demandada(demanda_c3)
        r = red.simular_operacion("B1")
        assert np.isclose(r["costo_total"], costo)
        assert np.isclose(r["generacion_total"], demanda_c2 + demanda_c3)
        if costo == 0:
            np.testing.assert_allclose(r["voltajes"], 1, atol=1e-9)
            np.testing.assert_allclose(r["flujos"]["p_origen"], 0, atol=1e-9)
    print("OK: demanda nula, alta y capacidad máxima.")

    # 4. Errores controlados de operación y topología
    red = crear_sistema_base()
    esperar_error(
        lambda: red.simular_operacion("B99"), "referencia no existe"
    )
    red.buscar_elemento("C3").set_potencia_demandada(100)
    esperar_error(
        lambda: red.simular_operacion("B1"), "capacidad máxima"
    )
    red = crear_sistema_base()
    red.agregar_elemento(Barra("B4"))
    esperar_error(lambda: red.simular_operacion("B1"), "referencia: B4")
    print("OK: referencia inexistente, déficit y barra aislada.")

    # 5. Integridad de las conexiones (cada red se crea desde cero)
    red = crear_sistema_base()
    red.agregar_elemento(Generador("G3", 0, 50, 20))
    esperar_error(
        red.validar_conexiones, "sin conexión a una barra: G3"
    )
    red = crear_sistema_base()
    red.buscar_barra("B2").agregar_generador(red.buscar_elemento("G1"))
    esperar_error(red.validar_conexiones, "G1 conectado más de una vez")
    red = crear_sistema_base()
    red.buscar_barra("B2").agregar_carga(Carga("C4", 10))
    esperar_error(red.validar_conexiones, "C4 no registrado")
    print("OK: elementos sin conexión, duplicados y no registrados.")

    # La simulación principal no se ha modificado.
    assert np.isclose(sistema.capacidad_demanda_total(), 90)
    assert np.isclose(sistema.capacidad_actual_despachada(), 90)
    print("\nTodas las pruebas superadas.")


if __name__ == "__main__":
    ejecutar_pruebas()
