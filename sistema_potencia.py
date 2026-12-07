"""Modelo eléctrico, estructuras de datos y algoritmos del simulador."""

import numpy as np


class ElementoRed:
    """Representa un elemento identificado de la red eléctrica.

    El atributo público id_elemento identifica al objeto.
    """

    def __init__(self, id_elemento):
        """Inicializa el identificador del elemento.

        Args:
            id_elemento (str): Identificador del elemento.
        """
        self.id_elemento = id_elemento


class Generador(ElementoRed):
    """Modela un generador con límites de potencia y costo marginal.

    Las potencias se expresan en MW y el costo marginal en $/MWh.
    La potencia despachada puede ser cero si la unidad está apagada.
    """

    def __init__(
        self, id_elemento: str, potencia_min: float,
        potencia_max: float, costo_operativo: float,
    ):
        """Inicializa un generador apagado.

        Args:
            id_elemento (str): Identificador del generador.
            potencia_min (float): Potencia mínima en MW.
            potencia_max (float): Potencia máxima en MW.
            costo_operativo (float): Costo marginal en $/MWh.

        Raises:
            ValueError: Si las potencias o el costo son negativos, o si
                la potencia mínima supera la máxima.
        """
        super().__init__(id_elemento)
        if potencia_min < 0 or potencia_max < 0:
            raise ValueError("Las potencias no pueden ser negativas.")
        if potencia_min > potencia_max:
            raise ValueError(
                "La potencia mínima no puede ser mayor a la potencia "
                "máxima."
            )
        if costo_operativo < 0:
            raise ValueError("El costo operativo no puede ser negativo.")

        self.__potencia_min = potencia_min
        self.__potencia_max = potencia_max
        self.__potencia_despachada = 0.0
        self.__costo_operativo = costo_operativo

    def get_potencia_maxima(self) -> float:
        """Retorna la potencia máxima del generador.

        Returns:
            float: Potencia máxima en MW.
        """
        return self.__potencia_max

    def get_potencia_minima(self) -> float:
        """Retorna la potencia mínima del generador.

        Returns:
            float: Potencia mínima en MW.
        """
        return self.__potencia_min

    def get_potencia_despachada(self) -> float:
        """Retorna la potencia actualmente despachada.

        Returns:
            float: Potencia despachada en MW.
        """
        return self.__potencia_despachada

    def set_potencia_despachada(self, new):
        """Actualiza la potencia despachada del generador.

        El valor cero representa una unidad apagada.

        Args:
            new (float): Potencia solicitada en MW.

        Raises:
            ValueError: Si la potencia no nula está fuera de los
                límites.
        """
        # Permite apagar el generador
        if new == 0:
            self.__potencia_despachada = 0.0
            return

        # Comprueba el límite inferior
        if new < self.__potencia_min:
            raise ValueError("La potencia es menor al mínimo permitido.")

        # Comprobar el límite superior
        if new > self.__potencia_max:
            raise ValueError("La potencia supera el máximo permitido.")
        self.__potencia_despachada = new

    def get_costo(self):
        """Retorna el costo marginal del generador.

        Returns:
            float: Costo marginal en $/MWh.
        """
        return self.__costo_operativo

    def set_costo(self, new):
        """Actualiza el costo marginal del generador.

        Args:
            new (float): Costo marginal en $/MWh.

        Raises:
            ValueError: Si el costo no es mayor o igual a cero.
        """
        if new >= 0:
            self.__costo_operativo = new
        else:
            raise ValueError("El costo debe ser positivo")


class Carga(ElementoRed):
    """Representa una demanda de potencia activa en MW."""

    def __init__(self, id_elemento: str, potencia_demandada: float):
        """Inicializa la demanda de una carga.

        Args:
            id_elemento (str): Identificador de la carga.
            potencia_demandada (float): Demanda en MW.

        Raises:
            ValueError: Si la demanda es negativa.
        """
        super().__init__(id_elemento)
        if potencia_demandada < 0:
            raise ValueError("La potencia demandada no puede ser negativa.")
        self.__potencia_demandada = potencia_demandada

    def get_potencia_demandada(self):
        """Retorna la demanda de la carga.

        Returns:
            float: Potencia demandada en MW.
        """
        return self.__potencia_demandada

    def set_potencia_demandada(self, potencia):
        """Actualiza la demanda de la carga.

        Args:
            potencia (float): Nueva demanda en MW.

        Raises:
            ValueError: Si la demanda no es mayor o igual a cero.
        """
        if potencia >= 0:
            self.__potencia_demandada = potencia
        else:
            raise ValueError("La potencia demandada no puede ser negativa.")


class Barra(ElementoRed):
    """Agrupa generadores y cargas conectados a un nodo eléctrico.

    Las colecciones internas se consultan mediante tuplas.
    """

    def __init__(self, id_elemento: str):
        """Inicializa una barra sin generadores ni cargas.

        Args:
            id_elemento (str): Identificador de la barra.
        """
        super().__init__(id_elemento)
        self.__generadores = []
        self.__cargas = []

    def agregar_generador(self, generador):
        """Conecta un generador a la barra.

        La conexión única y el registro se verifican en SistemaPotencia.

        Args:
            generador (Generador): Objeto que se desea conectar.

        Raises:
            ValueError: Si el objeto no es del tipo requerido.
        """
        if not isinstance(generador, Generador):
            raise ValueError(
                "El elemento debe ser un objeto de la clase Generador."
            )
        self.__generadores.append(generador)

    def agregar_carga(self, carga):
        """Conecta una carga a la barra.

        La conexión única y el registro se verifican en SistemaPotencia.

        Args:
            carga (Carga): Objeto que se desea conectar.

        Raises:
            ValueError: Si el objeto no es del tipo requerido.
        """
        if not isinstance(carga, Carga):
            raise ValueError(
                "El elemento debe ser un objeto de la clase Carga"
            )
        self.__cargas.append(carga)

    def calcular_generacion_total(self):
        """Suma las potencias despachadas de la barra.

        Returns:
            float: Generación activa total en MW.
        """
        potencias = np.fromiter(
            (g.get_potencia_despachada() for g in self.__generadores),
            dtype=float,
        )

        return float(np.sum(potencias))

    def calcular_demanda_total(self):
        """Suma las demandas de las cargas de la barra.

        Returns:
            float: Demanda activa total en MW.
        """
        potencias = np.fromiter(
            (c.get_potencia_demandada() for c in self.__cargas),
            dtype=float,
        )

        return float(np.sum(potencias))

    def calcular_potencia_neta(self):
        """Calcula la generación menos la demanda de la barra.

        Returns:
            float: Potencia activa neta en MW.
        """
        return self.calcular_generacion_total() - self.calcular_demanda_total()

    def get_generadores(self):
        """Retorna los generadores conectados a la barra.

        Returns:
            tuple: Referencias a los generadores conectados.
        """
        return tuple(self.__generadores)

    def get_cargas(self):
        """Retorna las cargas conectadas a la barra.

        Returns:
            tuple: Referencias a las cargas conectadas.
        """
        return tuple(self.__cargas)


class LineaDeTransmision(ElementoRed):
    """Modela una línea inductiva sin resistencia ni derivaciones.

    La reactancia se expresa en p.u. sobre la base del sistema.
    """

    def __init__(
        self, id_elemento: str, barra_origen: Barra,
        barra_destino: Barra, reactancia: float,
    ):
        """Inicializa una línea entre dos barras distintas.

        Args:
            id_elemento (str): Identificador de la línea.
            barra_origen (Barra): Barra de origen.
            barra_destino (Barra): Barra de destino.
            reactancia (float): Reactancia serie en p.u.

        Raises:
            ValueError: Si los extremos no son barras distintas o si
                la reactancia es menor o igual a cero.
        """
        super().__init__(id_elemento)
        if not isinstance(barra_origen, Barra):
            raise ValueError(
                "La barra de origen debe ser un objeto de tipo Barra."
            )
        if not isinstance(barra_destino, Barra):
            raise ValueError(
                "La barra de destino debe ser un objeto de tipo Barra."
            )
        if barra_origen is barra_destino:
            raise ValueError(
                "Las barras deben estar separadas por una línea de "
                "transmisión."
            )
        if reactancia < 0:
            raise ValueError("La reactancia debe ser positiva.")
        if reactancia == 0:
            raise ValueError(
                "La reactancia no puede ser cero dado que las barras "
                "serían iguales."
            )

        self.__barra_origen = barra_origen
        self.__barra_destino = barra_destino
        self.__reactancia = reactancia

    def get_barra_origen(self):
        """Retorna la barra de origen.

        Returns:
            Barra: Objeto situado en el origen.
        """
        return self.__barra_origen

    def get_barra_destino(self):
        """Retorna la barra de destino.

        Returns:
            Barra: Objeto situado en el destino.
        """
        return self.__barra_destino

    def get_reactancia(self):
        """Retorna la reactancia serie de la línea.

        Returns:
            float: Reactancia en p.u.
        """
        return self.__reactancia

    def calcular_susceptancia(self):
        """Calcula el inverso positivo de la reactancia.

        Returns:
            float: Valor 1/X en p.u., opuesto a Im(1/(jX)).
        """
        return 1 / self.__reactancia


class Transformador(ElementoRed):
    """Reserva una clase para una futura ampliación del modelo.

    No participa en Ybus ni en el flujo de red actual.
    """

    def __init__(self, id_elemento: str):
        """Inicializa el identificador del transformador.

        Args:
            id_elemento (str): Identificador del transformador.
        """
        super().__init__(id_elemento)


class SistemaPotencia:
    """Administra la topología, el despacho y el flujo de red.

    Mantiene una lista de elementos y dos índices hash privados.
    El flujo usa un modelo lineal de corrientes constantes, no un
    flujo AC completo ni un despacho con restricciones de red.
    """

    def __init__(self, id_sistema):
        """Inicializa un sistema sin elementos registrados.

        Args:
            id_sistema (str): Identificador del sistema.
        """
        self.id_sistema = id_sistema
        self.__elementos = []
        self.__barras = {}
        self.__indice_elementos = {}

    def agregar_elemento(self, elemento):
        """Registra un elemento y actualiza sus índices hash.

        Args:
            elemento (ElementoRed): Objeto que se desea registrar.

        Raises:
            ValueError: Si el tipo es incorrecto o el ID ya existe.
        """
        if not isinstance(elemento, ElementoRed):
            raise ValueError("El elemento debe pertenecer a ElementoRed.")
        id_elemento = elemento.id_elemento

        # Verifica duplicados mediante Hash
        if id_elemento in self.__indice_elementos:
            raise ValueError(f"Ya existe un elemento con ID: {id_elemento}")

        # Almacena en la lista general
        self.__elementos.append(elemento)

        # Registra en el diccionario general
        self.__indice_elementos[id_elemento] = elemento

        # Registra en el diccionario de barras
        if isinstance(elemento, Barra):
            self.__barras[id_elemento] = elemento

    def buscar_elemento(self, id_elemento):
        """Busca un elemento mediante su identificador.

        Complejidad temporal promedio O(1).

        Args:
            id_elemento (str): Identificador buscado.

        Returns:
            ElementoRed o None: Objeto encontrado, o None.
        """
        return self.__indice_elementos.get(id_elemento)

    def buscar_barra(self, id_barra):
        """Busca una barra mediante su identificador.

        Complejidad temporal promedio O(1).

        Args:
            id_barra (str): Identificador buscado.

        Returns:
            Barra o None: Objeto encontrado, o None.
        """
        return self.__barras.get(id_barra)

    def eliminar_elemento(self, id_elemento):
        """Elimina un elemento de la lista y los índices.

        No elimina automáticamente las conexiones asociadas. Si el
        identificador no existe, imprime un aviso y retorna.

        Args:
            id_elemento (str): Identificador que se desea eliminar.
        """
        elemento = self.buscar_elemento(id_elemento)
        if elemento is None:
            print("No se encontró el elemento.")
            return

        # Elimina de la lista general
        self.__elementos.remove(elemento)

        # Elimina del diccionario general
        del self.__indice_elementos[id_elemento]

        # Si es una barra elimina del diccionario de barras
        if isinstance(elemento, Barra):
            del self.__barras[id_elemento]

    def get_elemento(self):
        """Retorna una copia superficial de la lista de elementos.

        Returns:
            list: Elementos registrados en el sistema.
        """
        return self.__elementos.copy()

    def capacidad_demanda_total(self):
        """Calcula la demanda de todas las cargas registradas.

        Returns:
            float: Demanda total en MW.
        """
        demanda_total = 0.0
        for elemento in self.__elementos:
            if isinstance(elemento, Carga):
                demanda_total = (
                    demanda_total + elemento.get_potencia_demandada()
                )
        return demanda_total

    def capacidad_maxima_total_generadores(self):
        """Suma las potencias máximas de los generadores.

        Returns:
            float: Capacidad máxima en MW.
        """
        capacidad_maxima_total = 0.0
        for generadores in self.__elementos:
            if isinstance(generadores, Generador):
                capacidad_maxima_total += generadores.get_potencia_maxima()
        return capacidad_maxima_total

    def capacidad_actual_despachada(self):
        """Suma las potencias despachadas de los generadores.

        Returns:
            float: Generación activa total en MW.
        """
        capacidad_actual_despachada = 0.0
        for actual in self.__elementos:
            if isinstance(actual, Generador):
                capacidad_actual_despachada += actual.get_potencia_despachada()
        return capacidad_actual_despachada

    def satisfacer_demanda(self):
        """Comprueba si la capacidad máxima cubre la demanda.

        No comprueba mínimos técnicos ni restricciones de red.

        Returns:
            bool: True si la capacidad es suficiente; False si no.
        """
        if (
            self.capacidad_maxima_total_generadores()
            >= self.capacidad_demanda_total()
        ):
            print(
                "Si se puede satisfacer la demanda con los generadores "
                "existentes"
            )
            return True
        else:
            print("No se puede satisfacer la demanda de las cargas.")
            return False

    def balance_actual_potencias(self):
        """Calcula la diferencia entre generación y demanda.

        Returns:
            float: Balance activo en MW.
        """
        return (
            self.capacidad_actual_despachada()
            - self.capacidad_demanda_total()
        )

    def ordenar_generadores_por_costo(self):
        """Ordena los generadores por costo marginal creciente.

        Returns:
            list: Generadores ordenados mediante Mergesort.
        """
        generadores = [
            elemento for elemento in self.__elementos
            if isinstance(elemento, Generador)
        ]
        return self._mergesort(generadores)

    def _mergesort(self, generadores):
        """Ordena recursivamente los generadores por costo.

        Args:
            generadores (list): Generadores que se deben ordenar.

        Returns:
            list: Generadores ordenados por costo creciente.
        """
        if len(generadores) <= 1:
            return generadores

        medio = len(generadores) // 2
        izquierda = self._mergesort(generadores[:medio])
        derecha = self._mergesort(generadores[medio:])

        return self._mezclar(izquierda, derecha)

    def _mezclar(self, izquierda, derecha):
        """Fusiona dos listas ordenadas por costo.

        Args:
            izquierda (list): Primera lista ordenada.
            derecha (list): Segunda lista ordenada.

        Returns:
            list: Lista fusionada y ordenada de forma estable.
        """
        resultado = []
        i = 0
        j = 0

        while i < len(izquierda) and j < len(derecha):
            if izquierda[i].get_costo() <= derecha[j].get_costo():
                resultado.append(izquierda[i])
                i += 1
            else:
                resultado.append(derecha[j])
                j += 1

        resultado.extend(izquierda[i:])
        resultado.extend(derecha[j:])
        return resultado

    def despachar_economicamente(self):
        """Ejecuta el despacho por orden de mérito.

        Supone costos marginales constantes y no impone restricciones
        de transmisión. Actualiza las potencias de los generadores.

        Returns:
            float: Costo total de generación en $/h.

        Raises:
            NotImplementedError: Si existen mínimos técnicos positivos.
            ValueError: Si la capacidad es inferior a la demanda.
        """
        # Ordena generadores por costo
        generadores = self.ordenar_generadores_por_costo()

        # Verifica las hipótesis del modelo
        for generador in generadores:
            if generador.get_potencia_minima() > 0:
                raise NotImplementedError(
                    "El despacho con mínimos técnicos positivos "
                    "se implementará en una etapa posterior."
                )

        # Obtiene demanda y capacidad máxima
        demanda = self.capacidad_demanda_total()

        capacidad = sum(g.get_potencia_maxima() for g in generadores)

        # Verifica factibilidad
        if demanda > capacidad:
            raise ValueError(
                "La capacidad máxima no permite "
                "satisfacer la demanda."
            )

        # Reinicia el despacho anterior
        for generador in generadores:
            generador.set_potencia_despachada(0)

        # Asigna generación por orden de mérito
        demanda_restante = demanda
        for generador in generadores:
            if demanda_restante <= 0:
                break
            potencia = min(generador.get_potencia_maxima(), demanda_restante)
            generador.set_potencia_despachada(potencia)
            demanda_restante -= potencia

        # Calcula el costo operativo total
        costo_total = sum(
            g.get_potencia_despachada() * g.get_costo()
            for g in generadores
        )

        return costo_total

    def despachar_con_minimos(self, ids_activos):
        """Despacha una selección respetando sus límites técnicos.

        Args:
            ids_activos (iterable): Identificadores de unidades activas.

        Returns:
            float: Costo total de generación en $/h.

        Raises:
            ValueError: Si los IDs son inválidos o repetidos, o si la
                selección no permite satisfacer la demanda.
        """
        generadores = self.ordenar_generadores_por_costo()
        # Valida los identificadores
        ids_activos = list(ids_activos)

        if len(ids_activos) != len(set(ids_activos)):
            raise ValueError("Hay identificadores repetidos.")

        for id_generador in ids_activos:
            elemento = self.buscar_elemento(id_generador)
            if not isinstance(elemento, Generador):
                raise ValueError(f"{id_generador} no es un generador válido.")

        # Obtiene demanda
        demanda = self.capacidad_demanda_total()

        # Calcula despacho sin modificar el sistema
        resultado = self._evaluar_seleccion(
            generadores, set(ids_activos), demanda
        )

        if resultado is None:
            raise ValueError(
                "No existe un despacho factible "
                "con los generadores seleccionados."
            )
        potencias, costo_total = resultado

        # Aplica las potencias calculadas
        for g in generadores:
            g.set_potencia_despachada(
                potencias[g.id_elemento]
            )
        return costo_total

    def seleccionar_generadores_automaticamente(self):
        """Selecciona generadores mediante una heurística Greedy.

        Prioriza costos bajos y respeta mínimos técnicos. No garantiza
        el óptimo global ni encontrar toda selección factible.

        Returns:
            list: Identificadores de las unidades seleccionadas.

        Raises:
            ValueError: Si la heurística no encuentra una selección
                factible.
        """
        demanda = self.capacidad_demanda_total()
        if demanda == 0:
            return []
        # Generadores ordenados mediante Mergesort
        generadores = self.ordenar_generadores_por_costo()

        seleccionados = []

        minimo_acumulado = 0.0
        maximo_acumulado = 0.0
        tolerancia = 1e-9

        for generador in generadores:
            p_min = generador.get_potencia_minima()
            p_max = generador.get_potencia_maxima()

            # Ignora generadores sin capacidad
            if p_max == 0:
                continue

            # No incorpora mínimos incompatibles
            if minimo_acumulado + p_min > demanda + tolerancia:
                continue

            # Selecciona generador
            seleccionados.append(generador.id_elemento)

            minimo_acumulado += p_min
            maximo_acumulado += p_max

            # Capacidad suficiente para cubrir demanda
            if maximo_acumulado >= demanda - tolerancia:
                return seleccionados

        raise ValueError(
            "La heurística no encontró un conjunto factible "
            "Podría existir otra combinación de generadores."
        )

    def _calcular_costo_seleccion(self, generadores, ids_activos, demanda):
        """Calcula el costo de una selección.

        Args:
            generadores (list): Generadores ordenados por costo.
            ids_activos (iterable): Identificadores de unidades activas.
            demanda (float): Potencia demandada en MW.

        Returns:
            float o None: Costo en $/h, o None si no es factible.
        """
        resultado = self._evaluar_seleccion(generadores, ids_activos, demanda)

        if resultado is None:
            return None
        potencias, costo_total = resultado
        return costo_total

    def seleccionar_generadores_mejorado(self):
        """Mejora la selección Greedy mediante intercambios uno a uno.

        Evalúa intercambios sobre la selección inicial. No garantiza el
        óptimo global.

        Returns:
            list: Identificadores seleccionados, ordenados por costo.

        Raises:
            ValueError: Si Greedy no encuentra una solución inicial.
        """
        demanda = self.capacidad_demanda_total()
        generadores = self.ordenar_generadores_por_costo()

        # Obtiene solución inicial Greedy
        seleccion_inicial = (self.seleccionar_generadores_automaticamente())

        # Si todos los mínimos técnicos son cero,
        # Greedy ya encuentra el óptimo global del modelo básico.
        if all(g.get_potencia_minima() == 0 for g in generadores):
            return seleccion_inicial

        activos = set(seleccion_inicial)

        # Calcula costo inicial
        mejor_costo = self._calcular_costo_seleccion(
            generadores, activos, demanda
        )

        mejor_seleccion = activos.copy()

        # Prueba intercambios 1 a 1
        for id_saliente in seleccion_inicial:
            for candidato in generadores:
                id_entrante = candidato.id_elemento

                # No intercambia por otro que ya está activo
                if id_entrante in activos:
                    continue

                # Construye selección alternativa
                nueva_seleccion = activos.copy()
                nueva_seleccion.remove(id_saliente)
                nueva_seleccion.add(id_entrante)

                # Evalúa alternativa
                nuevo_costo = self._calcular_costo_seleccion(
                    generadores, nueva_seleccion, demanda
                )

                # Conserva si mejora el costo
                if nuevo_costo is not None:
                    if nuevo_costo < mejor_costo - 1e-9:
                        mejor_costo = nuevo_costo
                        mejor_seleccion = nueva_seleccion

        # Retorna identificadores ordenados por costo
        return [
            g.id_elemento
            for g in generadores
            if g.id_elemento in mejor_seleccion
        ]

    def _evaluar_seleccion(self, generadores, ids_activos, demanda):
        """Evalúa una selección sin modificar los generadores.

        Args:
            generadores (list): Generadores ordenados por costo.
            ids_activos (iterable): Identificadores de unidades activas.
            demanda (float): Potencia demandada en MW.

        Returns:
            tuple o None: Diccionario de potencias en MW y costo en $/h,
                o None si la selección no es factible.
        """
        activos = set(ids_activos)

        # Obtiene los generadores seleccionados
        seleccionados = [
            g for g in generadores
            if g.id_elemento in activos
        ]

        # Calcula restricciones de generación
        minimo_total = sum(
            g.get_potencia_minima()
            for g in seleccionados
        )

        maximo_total = sum(
            g.get_potencia_maxima()
            for g in seleccionados
        )

        tolerancia = 1e-9

        # Comprueba factibilidad
        if minimo_total > demanda + tolerancia:
            return None

        if maximo_total < demanda - tolerancia:
            return None

        # Inicializa las potencias propuestas
        potencias = {
            g.id_elemento: 0.0
            for g in generadores
        }

        restante = max(0.0, demanda - minimo_total)
        costo_total = 0.0

        # Distribuye generación adicional por costo
        for g in seleccionados:
            disponible = (g.get_potencia_maxima() - g.get_potencia_minima())

            adicional = min(disponible, restante)
            potencia = (g.get_potencia_minima() + adicional)
            potencias[g.id_elemento] = potencia
            restante = max(0.0, restante - adicional)
            costo_total += potencia * g.get_costo()

        return potencias, costo_total

    def construir_matriz_admitancia(self):
        """Construye Ybus mediante operaciones vectorizadas.

        Usa líneas inductivas sin derivaciones.

        Returns:
            tuple: Matriz compleja de admitancia en p.u. e IDs de
                barras.

        Raises:
            ValueError: Si no hay barras, existen extremos no
                registrados o las reactancias no son positivas y
                finitas.
        """
        # Identificadores de las barras
        ids_barras = list(self.__barras)
        n = len(ids_barras)

        if n == 0:
            raise ValueError("El sistema no contiene barras.")

        # Asociación entre identificador e índice matricial
        indices = {
            id_barra: i
            for i, id_barra in enumerate(ids_barras)
        }

        # Obtiene las líneas de transmisión
        lineas = [
            elemento for elemento in self.__elementos
            if isinstance(elemento, LineaDeTransmision)
        ]

        # Índices de las barras de origen y destino
        try:
            origen = np.array([
                indices[linea.get_barra_origen().id_elemento]
                for linea in lineas
            ], dtype=int)

            destino = np.array([
                indices[linea.get_barra_destino().id_elemento]
                for linea in lineas
            ], dtype=int)

        except KeyError as error:
            raise ValueError(
                "Hay líneas conectadas a barras no registradas.") from error

        # Vector de reactancias
        x = np.array([
            linea.get_reactancia() for linea in lineas
        ], dtype=float)

        if np.any(~np.isfinite(x)) or np.any(x <= 0):
            raise ValueError(
                "Las reactancias deben ser finitas y positivas."
            )

        # Vector de admitancias
        y = 1 / (1j * x)

        # Inicialización de la matriz
        y_bus = np.zeros((n, n), dtype=complex)

        # Elementos de la diagonal principal
        np.add.at(y_bus, (origen, origen), y)
        np.add.at(y_bus, (destino, destino), y)

        # Elementos fuera de la diagonal
        np.add.at(y_bus, (origen, destino), -y)
        np.add.at(y_bus, (destino, origen), -y)

        return y_bus, ids_barras

    def construir_matriz_admitancia_tradicional(self):
        """Construye Ybus con un ciclo sobre las líneas.

        Se utiliza solo como referencia para el benchmark.

        Returns:
            tuple: Matriz compleja de admitancia en p.u. e IDs de
                barras.

        Raises:
            ValueError: Si no hay barras, existen extremos no
                registrados o las reactancias no son positivas y
                finitas.
        """
        ids_barras = list(self.__barras)
        n = len(ids_barras)

        if n == 0:
            raise ValueError("El sistema no contiene barras.")

        indices = {
            b: i for i, b in enumerate(ids_barras)
        }

        lineas = [
            e for e in self.__elementos
            if isinstance(e, LineaDeTransmision)
        ]

        y_bus = np.zeros((n, n), dtype=complex)

        for linea in lineas:
            try:
                i = indices[linea.get_barra_origen().id_elemento]
                k = indices[linea.get_barra_destino().id_elemento]

            except KeyError as error:
                raise ValueError(
                    "Hay líneas conectadas a barras no registradas."
                ) from error

            x = linea.get_reactancia()

            if not np.isfinite(x) or x <= 0:
                raise ValueError(
                    "Las reactancias deben ser finitas y positivas."
                )

            y = 1 / (1j * x)

            # Elementos de la diagonal
            y_bus[i, i] += y
            y_bus[k, k] += y

            # Elementos fuera de la diagonal
            y_bus[i, k] -= y
            y_bus[k, i] -= y

        return y_bus, ids_barras

    def construir_vector_potencias(self):
        """Construye el vector de potencias activas netas.

        Returns:
            tuple: Arreglo de potencias en MW e IDs de barras.

        Raises:
            ValueError: Si no hay barras o las potencias no son finitas.
        """
        ids_barras = list(self.__barras)

        if not ids_barras:
            raise ValueError("El sistema no contiene barras.")

        barras = self.__barras.values()

        # Vector de generación
        generacion = np.fromiter(
            (b.calcular_generacion_total() for b in barras),
            dtype=float,
        )

        # Vector de demanda
        demanda = np.fromiter(
            (b.calcular_demanda_total() for b in barras),
            dtype=float,
        )

        # Cálculo vectorizado de potencia neta
        potencias = generacion - demanda

        if not np.all(np.isfinite(potencias)):
            raise ValueError("Las potencias netas deben ser finitas.")

        return potencias, ids_barras

    def construir_vector_corrientes(self, s_base=100.0):
        """Estima el vector de corrientes netas inyectadas.

        Aproxima I por P en p.u., suponiendo V nominal igual a 1+j0
        y Q especificada igual a cero. No resuelve un flujo AC.

        Args:
            s_base (float): Potencia base positiva y finita en MVA.

        Returns:
            tuple: Corrientes complejas en p.u. e IDs de barras.

        Raises:
            ValueError: Si la base o las potencias netas son inválidas.
        """
        if not np.isfinite(s_base) or s_base <= 0:
            raise ValueError(
                "La potencia base debe ser finita y positiva."
            )

        potencias, ids_barras = self.construir_vector_potencias()

        # Conversión a por unidad
        potencias_pu = potencias / s_base

        # Aproximación de corrientes complejas
        corrientes = potencias_pu.astype(complex)

        return corrientes, ids_barras

    def construir_sistema_reducido(
        self,
        id_barra_ref,
        voltaje_ref=1.0 + 0.0j,
        s_base=100.0,
    ):
        """Construye el sistema lineal con voltaje de referencia fijo.

        Args:
            id_barra_ref (str): Identificador de la barra de referencia.
            voltaje_ref (complex): Voltaje de referencia en p.u.
            s_base (float): Potencia base en MVA.

        Returns:
            tuple: Matriz reducida, vector de corrientes modificado en
                p.u. e IDs de las barras desconocidas.

        Raises:
            ValueError: Si hay conexiones, topología, referencia, base
                o corrientes inválidas, o menos de dos barras.
        """
        # Validación de las conexiones eléctricas
        self.validar_conexiones()
        # Construcción de la matriz y el vector
        y_bus, ids_barras = self.construir_matriz_admitancia()

        corrientes, ids_i = self.construir_vector_corrientes(
            s_base
        )

        # Validaciones
        if ids_barras != ids_i:
            raise ValueError(
                "El orden de las barras no coincide."
            )

        if len(ids_barras) < 2:
            raise ValueError(
                "El sistema debe contener al menos dos barras."
            )

        if id_barra_ref not in ids_barras:
            raise ValueError(
                "La barra de referencia no existe."
            )

        if not np.isfinite(voltaje_ref):
            raise ValueError(
                "El voltaje de referencia debe ser finito."
            )

        if not np.isclose(
            np.sum(corrientes), 0.0, atol=1e-9, rtol=0.0
        ):
            raise ValueError(
                "Las corrientes inyectadas no están balanceadas."
            )

        # Validación de la conectividad
        self.validar_conectividad(id_barra_ref)

        # Índice de la barra de referencia
        indice_ref = ids_barras.index(id_barra_ref)

        # Máscara de barras con voltajes desconocidos
        mascara = np.arange(len(ids_barras)) != indice_ref

        # Matriz de admitancia reducida
        y_reducida = y_bus[np.ix_(mascara, mascara)]

        # Admitancias asociadas a la barra de referencia
        y_referencia = y_bus[mascara, indice_ref]

        # Vector de corrientes modificado
        i_reducida = (
            corrientes[mascara]
            - y_referencia * voltaje_ref
        )

        # Identificadores de las barras conservadas
        ids_incognitas = np.array(ids_barras)[mascara].tolist()

        return y_reducida, i_reducida, ids_incognitas

    def resolver_flujo_red(
        self,
        id_barra_ref,
        voltaje_ref=1.0 + 0.0j,
        s_base=100.0,
    ):
        """Resuelve el sistema lineal mediante numpy.linalg.solve.

        Args:
            id_barra_ref (str): Identificador de la barra de referencia.
            voltaje_ref (complex): Voltaje de referencia en p.u.
            s_base (float): Potencia base en MVA.

        Returns:
            tuple: Voltajes complejos en p.u. e IDs de barras.

        Raises:
            ValueError: Si la red es inválida o el sistema no se
                resuelve.
        """
        # Construcción del sistema reducido
        y_red, i_red, _ = self.construir_sistema_reducido(
            id_barra_ref, voltaje_ref, s_base
        )

        # Resolución matricial
        try:
            voltajes_incognitas = np.linalg.solve(y_red, i_red)

        except np.linalg.LinAlgError as error:
            raise ValueError(
                "No se pudo resolver el sistema reducido. "
                "Verifique la conectividad de la red."
            ) from error

        # Identificación de las barras
        ids_barras = list(self.__barras)
        indice_ref = ids_barras.index(id_barra_ref)

        # Máscara de barras desconocidas
        mascara = np.arange(len(ids_barras)) != indice_ref

        # Construcción del vector completo de voltajes
        voltajes = np.empty(len(ids_barras), dtype=complex)

        # Asignación del voltaje de referencia
        voltajes[indice_ref] = voltaje_ref

        # Asignación vectorizada de los voltajes calculados
        voltajes[mascara] = voltajes_incognitas

        return voltajes, ids_barras

    def calcular_perfil_voltajes(
        self,
        id_barra_ref,
        voltaje_ref=1.0 + 0.0j,
        s_base=100.0,
    ):
        """Obtiene magnitudes y ángulos de los voltajes.

        Args:
            id_barra_ref (str): Identificador de la barra de referencia.
            voltaje_ref (complex): Voltaje de referencia en p.u.
            s_base (float): Potencia base en MVA.

        Returns:
            tuple: Magnitudes en p.u., ángulos en grados e IDs de
                barras.

        Raises:
            ValueError: Si no se puede resolver el flujo de red.
        """
        voltajes, ids_barras = self.resolver_flujo_red(
            id_barra_ref, voltaje_ref, s_base
        )

        # Magnitudes de los voltajes
        magnitudes = np.abs(voltajes)

        # Ángulos de fase en grados
        angulos = np.angle(voltajes, deg=True)

        return magnitudes, angulos, ids_barras

    def calcular_flujos_lineas(
        self, voltajes, ids_barras, s_base=100.0
    ):
        """Calcula corrientes y potencias en los extremos de las líneas.

        Las potencias de cada extremo son positivas hacia la línea.
        Se supone una impedancia serie puramente inductiva.

        Args:
            voltajes (array_like): Voltajes complejos en p.u.
            ids_barras (list): Identificadores en el orden de voltajes.
            s_base (float): Potencia base en MVA.

        Returns:
            dict: IDs, extremos, corrientes en p.u., potencias activas
                en MW, reactivas en MVAr y absorciones de las líneas.

        Raises:
            ValueError: Si la base, los voltajes, el orden o X son
                inválidos.
            KeyError: Si algún extremo no está registrado.
        """
        if not np.isfinite(s_base) or s_base <= 0:
            raise ValueError(
                "La potencia base debe ser positiva y finita."
            )

        voltajes = np.asarray(voltajes, dtype=complex)

        if (
            voltajes.shape != (len(ids_barras),)
            or not np.all(np.isfinite(voltajes))
            or list(ids_barras) != list(self.__barras)
        ):
            raise ValueError(
                "Vector de voltajes u orden de barras inválido."
            )

        # Asociación entre barras e índices
        indices = {
            id_barra: i
            for i, id_barra in enumerate(ids_barras)
        }

        # Obtención de las líneas de transmisión
        lineas = [
            e for e in self.__elementos
            if isinstance(e, LineaDeTransmision)
        ]

        ids_lineas = [linea.id_elemento for linea in lineas]

        ids_origen = [
            linea.get_barra_origen().id_elemento for linea in lineas
        ]

        ids_destino = [
            linea.get_barra_destino().id_elemento for linea in lineas
        ]

        # Índices de origen y destino
        origen = np.array(
            [indices[b] for b in ids_origen], dtype=int
        )

        destino = np.array(
            [indices[b] for b in ids_destino], dtype=int
        )

        # Vector de reactancias
        x = np.array(
            [linea.get_reactancia() for linea in lineas], dtype=float
        )

        if np.any(~np.isfinite(x)) or np.any(x <= 0):
            raise ValueError("Reactancias inválidas.")

        # Voltajes en los extremos de las líneas
        v_origen = voltajes[origen]
        v_destino = voltajes[destino]

        # Cálculo vectorizado de corrientes
        corrientes = (v_origen - v_destino) / (1j * x)

        # Potencias complejas en ambos extremos
        s_origen = s_base * v_origen * np.conj(corrientes)

        s_destino = -s_base * v_destino * np.conj(corrientes)

        # Potencia absorbida por las líneas
        s_absorbida = s_origen + s_destino

        return {
            "ids_lineas": ids_lineas,
            "origen": ids_origen,
            "destino": ids_destino,
            "corrientes": corrientes,
            "p_origen": s_origen.real,
            "q_origen": s_origen.imag,
            "p_destino": s_destino.real,
            "q_destino": s_destino.imag,
            "perdidas_activas": s_absorbida.real,
            "reactiva_absorbida": s_absorbida.imag,
        }

    def simular_operacion(
        self,
        id_barra_ref,
        voltaje_ref=1.0 + 0.0j,
        s_base=100.0,
        estrategia="merito",
    ):
        """Ejecuta el despacho económico y el flujo de red.

        Actualiza las potencias despachadas. No garantiza restricciones
        térmicas ni un óptimo global para las heurísticas.

        Args:
            id_barra_ref (str): Identificador de la barra de referencia.
            voltaje_ref (complex): Voltaje de referencia en p.u.
            s_base (float): Potencia base en MVA.
            estrategia (str): merito, greedy o mejorado.

        Returns:
            dict: Despacho, costo en $/h, generación y demanda en MW,
                voltajes, perfil, flujos y residuo máximo en p.u.

        Raises:
            ValueError: Si la estrategia, la red o la solución es
                inválida.
            NotImplementedError: Si mérito recibe mínimos positivos.
        """
        # Verifica las conexiones antes del despacho
        self.validar_conexiones()
        # Selección de la estrategia de despacho
        if estrategia == "merito":
            costo = self.despachar_economicamente()

        elif estrategia == "greedy":
            activos = (
                self.seleccionar_generadores_automaticamente()
            )
            costo = self.despachar_con_minimos(activos)

        elif estrategia == "mejorado":
            activos = self.seleccionar_generadores_mejorado()
            costo = self.despachar_con_minimos(activos)

        else:
            raise ValueError(
                "Estrategia de despacho desconocida."
            )

        # Resolución del flujo de red
        voltajes, ids_barras = self.resolver_flujo_red(
            id_barra_ref, voltaje_ref, s_base
        )

        # Cálculo de los flujos por líneas
        flujos = self.calcular_flujos_lineas(
            voltajes, ids_barras, s_base
        )

        # Verificación de la ecuación YV = I
        y_bus, ids_y = self.construir_matriz_admitancia()

        corrientes, ids_i = self.construir_vector_corrientes(
            s_base
        )

        if ids_y != ids_barras or ids_i != ids_barras:
            raise ValueError("Orden de barras inconsistente.")

        residuo = y_bus @ voltajes - corrientes

        error_maximo = float(np.max(np.abs(residuo)))

        if not np.isfinite(error_maximo) or error_maximo > 1e-9:
            raise ValueError(
                "La solución no satisface YV = I."
            )

        # Potencias despachadas por generador
        generadores = self.ordenar_generadores_por_costo()

        despacho = {
            g.id_elemento: g.get_potencia_despachada()
            for g in generadores
        }

        # Resultados completos
        return {
            "estrategia": estrategia,
            "costo_total": costo,
            "despacho": despacho,
            "generacion_total":
                self.capacidad_actual_despachada(),
            "demanda_total":
                self.capacidad_demanda_total(),
            "ids_barras": ids_barras,
            "voltajes": voltajes,
            "magnitudes": np.abs(voltajes),
            "angulos": np.angle(voltajes, deg=True),
            "flujos": flujos,
            "error_maximo": error_maximo,
        }

    def validar_conectividad(self, id_barra_ref):
        """Comprueba la conectividad mediante un recorrido DFS.

        Args:
            id_barra_ref (str): Barra desde la que comienza el
                recorrido.

        Raises:
            ValueError: Si la referencia o los extremos no están
                registrados
                o existen barras desconectadas.
        """
        if id_barra_ref not in self.__barras:
            raise ValueError("La barra de referencia no existe.")

        # Diccionario de barras vecinas
        vecinos = {
            id_barra: set()
            for id_barra in self.__barras
        }

        # Registro de conexiones
        for elemento in self.__elementos:
            if isinstance(elemento, LineaDeTransmision):
                barra_o = elemento.get_barra_origen()
                barra_d = elemento.get_barra_destino()

                origen = barra_o.id_elemento
                destino = barra_d.id_elemento

                if (
                    self.__barras.get(origen) is not barra_o
                    or self.__barras.get(destino) is not barra_d
                ):
                    raise ValueError(
                        "Hay líneas conectadas a barras no registradas."
                    )

                vecinos[origen].add(destino)
                vecinos[destino].add(origen)

        # Recorrido desde la barra de referencia
        visitadas = {id_barra_ref}
        pendientes = [id_barra_ref]

        while pendientes:
            actual = pendientes.pop()

            for vecino in vecinos[actual] - visitadas:
                visitadas.add(vecino)
                pendientes.append(vecino)

        # Identificación de barras desconectadas
        no_conectadas = sorted(set(vecinos) - visitadas)

        if no_conectadas:
            raise ValueError(
                "Barras sin conexión con la referencia: "
                + ", ".join(no_conectadas)
            )

    def validar_conexiones(self):
        """Verifica el registro y la conexión única de cargas y
        generadores.

        Raises:
            ValueError: Si existen objetos no registrados, conexiones
                duplicadas o elementos sin conexión.
        """
        # Generadores y cargas registrados en el sistema
        registrados = {
            e.id_elemento: e
            for e in self.__elementos
            if isinstance(e, (Generador, Carga))
        }

        # Diccionario de conexiones encontradas
        conexiones = {}

        for barra in self.__barras.values():
            elementos = (
                barra.get_generadores() + barra.get_cargas()
            )

            for elemento in elementos:
                identificador = elemento.id_elemento

                # Verifica que el objeto esté registrado
                if registrados.get(identificador) is not elemento:
                    raise ValueError(
                        f"Elemento {identificador} "
                        "no registrado en el sistema."
                    )

                # Detecta conexiones duplicadas
                if identificador in conexiones:
                    raise ValueError(
                        f"Elemento {identificador} "
                        "conectado más de una vez."
                    )

                conexiones[identificador] = barra.id_elemento

        # Detecta elementos sin conexión
        sin_conexion = sorted(
            registrados.keys() - conexiones.keys()
        )

        if sin_conexion:
            raise ValueError(
                "Elementos sin conexión a una barra: "
                + ", ".join(sin_conexion)
            )
