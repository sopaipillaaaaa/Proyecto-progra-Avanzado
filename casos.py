"""Casos de estudio compartidos por la demostración y las pruebas."""

from sistema_potencia import (
    Barra,
    Carga,
    Generador,
    LineaDeTransmision,
    SistemaPotencia,
)


def crear_sistema_base():
    """Crea el caso base de tres barras y 90 MW de demanda.

    Returns:
        SistemaPotencia: Red conectada sin despacho previo.
    """
    red = SistemaPotencia("SEP_01")
    b1, b2, b3 = (Barra(f"B{i}") for i in range(1, 4))
    g1 = Generador("G1", 0, 70, 10)
    g2 = Generador("G2", 0, 50, 20)
    c2, c3 = Carga("C2", 30), Carga("C3", 60)
    lineas = (
        LineaDeTransmision("L12", b1, b2, 0.20),
        LineaDeTransmision("L13", b1, b3, 0.40),
        LineaDeTransmision("L23", b2, b3, 0.25),
    )
    for elemento in (b1, b2, b3, g1, g2, c2, c3, *lineas):
        red.agregar_elemento(elemento)
    b1.agregar_generador(g1)
    b2.agregar_generador(g2)
    b2.agregar_carga(c2)
    b3.agregar_carga(c3)
    return red


def crear_sistema_minimos():
    """Crea el caso de 50 MW con mínimos técnicos positivos."""
    red = SistemaPotencia("SEP_MINIMOS")
    ba, bb = Barra("B1"), Barra("B2")
    generadores = (
        Generador("G1", 0, 40, 10),
        Generador("G2", 40, 60, 12),
        Generador("G3", 0, 100, 15),
    )
    carga = Carga("C1", 50)
    linea = LineaDeTransmision("L12", ba, bb, 0.20)
    for elemento in (ba, bb, *generadores, carga, linea):
        red.agregar_elemento(elemento)
    for generador in generadores:
        ba.agregar_generador(generador)
    bb.agregar_carga(carga)
    return red
