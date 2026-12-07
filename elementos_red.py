class ElementoRed:
    """
    Clase base de los elementos de la red.

    Atributos:
        __id (str): Identificador único del elemento.
        nombre (str): Nombre descriptivo.
    """

    def __init__(self, id: str, nombre: str):
        self.__id = id
        self.nombre = nombre

    def get_id(self) -> str:
        """
        Devuelve el id del elemento

        Return:
            str: String del id del elemento
        """
        return self.__id


class Generador(ElementoRed):
    """
    Unidad generadora que inyecta potencia al sistema en un nodo.
    
    Hereda id y nombre de ElementoRed. 

    Atributos:
        __nodo (int): Nodo al que se conecta el generador.
        __potencia_max (float): Potencia máxima del generador [MW].
        __potencia_min (float): Potencia mínima de operación del 
        generador [MW].
        __costo_operativo (float): Costo operativo del generador [$/MWh].
    """
    def __init__(self, id: str, nombre: str, potencia_max: float, 
                 potencia_min: float, costo_operativo: float, nodo: int):

        super().__init__(id, nombre)

        if potencia_max <= 0.0:
            raise ValueError(
                "El generador no puede operar por potencia máxima inválida"
            ) 

        if potencia_min < 0.0 or potencia_min > potencia_max:
            raise ValueError(
                "La potencia mínima debe estar entre 0 y la máxima"
            )
        
        self.__potencia_max = potencia_max        
        self.__potencia_min = potencia_min        
        self.__costo_operativo = costo_operativo
        self.__nodo = nodo   

    def get_potencia_max(self) -> float:
        """
        Devuelve la potencia máxima del generador.              
     
        Return:
            float: Potencia máxima del generador en MW.
        """
        return self.__potencia_max

    def get_potencia_min(self) -> float:
        """
        Devuelve la potencia mínima del generador.              
             
        Return:
            float: Potencia mínima del generador en MW.
        """
        return self.__potencia_min

    def get_costo_operativo(self) -> float:
        """
        Devuelve el costo operativo del generador.              
             
        Return:
            float: costo operativo del generador en $/MWh.
        """
        return self.__costo_operativo
    
    def get_nodo(self) -> int:
        """
        Devuelve el nodo al que está conectado el generador.              
    
        Return:
            int: Nodo al que está conectado el generador. 
        """
        return self.__nodo


class Carga(ElementoRed):
    """
    Consumo de potencia conectado a un nodo.
        
    Hereda id y nombre de ElementoRed. 
    
    Atributos:
        tipo_carga (str): Tipo de carga. Puede ser resistiva, capacitiva o 
        inductiva.
        __nodo (int): Nodo al que se conecta la carga.
        __demanda (float): Potencia demandada (MW).
    """
    TIPOS_CARGA_VALIDOS = ("Resistiva", "Capacitiva", "Inductiva")

    def __init__(self, id: str, nombre: str, tipo_carga: str, demanda: float,
                 nodo: int):

        super().__init__(id, nombre)

        if tipo_carga not in self.TIPOS_CARGA_VALIDOS:
            raise ValueError(
                "Tipo de carga inválido. " 
                f"Use uno de: {self.TIPOS_CARGA_VALIDOS}"
            )

        if demanda < 0.0:
            raise ValueError("La demanda no puede ser negativa")
        
        self.tipo_carga = tipo_carga
        self.__demanda = demanda  
        self.__nodo = nodo

    def get_demanda(self) -> float:
        """
        Devuelve la potencia demandada por la carga.

        Return: 
            float: Potencia demandada en MW.
        """    
        return self.__demanda
    
    def get_nodo(self) -> int:
        """
        Devuelve el nodo al que está conectado la carga.              
    
        Return:
            int: Nodo que se conecta la carga 
        """
        return self.__nodo     


class LineaTransmision(ElementoRed):
    """
    Línea que conecta dos elementos de la red, a través de un nodo
    origen y un nodo destino.

    Hereda id, nombre de ElementoRed

    Atributos:
        __capacidad_linea (float): Capacidad máxima de transporte de la 
        línea [MW].
        __nodo_origen (int): Nodo de origen. 
        __nodo_destino (int): Nodo de destino.
        __reactancia (float): Reactancia de la línea [p.u.].
    """  
    def __init__(self, id: str, nombre: str, capacidad_linea: float, 
                 nodo_origen: int, nodo_destino: int, reactancia: float):

        super().__init__(id, nombre)

        if capacidad_linea <= 0:
            raise ValueError("La capacidad de la línea debe ser positiva")

        if nodo_origen == nodo_destino:
            raise ValueError(
                "Los nodos origen y destino deben ser distintos"
            )
        
        if reactancia <= 0:
            raise ValueError("La reactancia debe ser positiva")

        self.__capacidad_linea = capacidad_linea   
        self.__nodo_origen = nodo_origen             
        self.__nodo_destino = nodo_destino           
        self.__reactancia = reactancia             

    def get_capacidad_linea(self) -> float:
        """
        Devuelve la capacidad de la línea.

        Return:
            float: Capacidad de la línea en MW.
        """
        return self.__capacidad_linea

    def get_reactancia(self) -> float:
        """
        Devuelve la reactancia de la línea.

        Return:
            float: Reactancia de la línea en p.u.
        """
        return self.__reactancia
   
    def get_nodo_origen(self) -> int:
        """
        Devuelve el nodo de origen de la línea.

        Return:
            int: Nodo origen
        """
        return self.__nodo_origen

    def get_nodo_destino(self) -> int:
        """
        Devuelve el nodo de destino de la línea.
        
        Return:
            int: Nodo destino
        """
        return self.__nodo_destino