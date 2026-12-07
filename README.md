# Sistemas eléctricos de potencia — EL4203

Proyecto final progra.

Simulador de despacho económico y flujo de red simplificado de corrientes constantes.

## Archivos

| Archivo | Contenido |
| --- | --- |
| `sistema_potencia.py` | Clases, tablas hash, Mergesort, despacho, Ybus, flujo de red y validación topológica. |
| `casos.py` | Redes de prueba reutilizables: tres barras y mínimos técnicos positivos. |
| `visualizacion.py` | Gráficos y exportación PDF/PNG. |
| `main.py` | Ejecución del caso base y exportación de gráficos. |
| `pruebas.py` | Comprobaciones numéricas, despacho, casos límite y errores controlados. |
| `benchmark.py` | Comparación de construcción tradicional y vectorizada de Ybus. |
| `requirements.txt` | Dependencias con las versiones verificadas. |

## Ejecución local

Se verificó con Python 3.13.5. Desde una terminal en la carpeta del proyecto, instalar las dependencias (preferentemente en un entorno virtual):

```bash
python -m pip install -r requirements.txt
```

Ejecutar de forma independiente:

```bash
python main.py
python pruebas.py
python benchmark.py
```

## Resultados esperados
El caso base satisface 90 MW de demanda con G1 = 70 MW y G2 = 20 MW, costo de `1100 $/h` y residuo matricial menor que 1e-9 p.u. Las pruebas también verifican demandas de 0, 110 y 120 MW, mínimos técnicos positivos (`580 $/h` con Greedy y `550 $/h` con búsqueda local) y excepciones ante configuraciones inválidas. El benchmark comprueba la equivalencia de las matrices; los tiempos dependen del equipo.
Los gráficos se guardan en las carpetas de salida que genera el programa. No se incluyen en el repositorio.

## Alcance

Costos marginales constantes, líneas puramente inductivas y modelo lineal de corrientes constantes. No es un flujo AC completo ni un despacho con restricciones de transmisión.

Integrantes
Andrés Araya
Renata Barrientos
