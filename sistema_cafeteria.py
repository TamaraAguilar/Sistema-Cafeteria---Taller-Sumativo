"""
Sistema de Gestión de Pedidos para una Cafetería
"""

import threading
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List

# ---------------------------------------------------------------------------- #
#                                     CLASES                                   #
# ---------------------------------------------------------------------------- #

class Producto(ABC):
  """
  Clase base que representa un producto de la cafetería.
  """

  def __init__(self, nombre, precio, codigo):
    self.__nombre = nombre
    self.__precio = precio
    self.__codigo = codigo

  def get_nombre(self):
    return self.__nombre

  def get_precio(self):
    return self.__precio

  def get_codigo(self):
    return self.__codigo

  def set_precio(self, nuevo_precio: float):
    if nuevo_precio > 0:
      self.__precio = precio
    else:
      print("El precio no puede ser negativo o cero.")

  @abstractmethod
  def calcular_precio_final(self) -> float:
    """
    Método abstracto para calcular el precio final del producto.
    """
    pass

  @abstractmethod
  def obtener_descripcion(self) -> str:
    """
    Método abstracto para obtener una descripción del producto.
    """
    pass

  def __str__(self):
    return f"{self.get_nombre()} - ${self.get_precio()}"

class Bebida(Producto):
  """
  Clase que representa una bebida en la cafetería.
  """

  def __init__(self, nombre: str, precio: float, codigo: str, tamanio: str, temperatura: str):
    super().__init__(nombre, precio, codigo)
    self.__tamanio = tamanio
    self.__temperatura = temperatura

  def get_tamanio(self) -> str:
    return self.__tamanio

  def get_temperatura(self) -> str:
    return self.__temperatura

  def calcular_precio_final(self) -> float:
    """
    Calcula el precio final considerando el tamaño.
    Aplica recargo según el tamaño.
    """
    precio_base = self.get_precio()
    multiplicador = {
      'pequeño': 1.0,
      'mediano': 1.3,
      'grande': 1.6
    }
    return precio_base * multiplicador.get(self.__tamanio.lower(), 1.0)

  def obtener_descripcion(self) -> str:
    return (f"Bebida: {self.get_nombre()} | "
            f"Tamaño: {self.__tamanio} | "
            f"Temperatura: {self.__temperatura} | "
            f"Precio: ${self.calcular_precio_final():.2f}")

class Alimento(Producto):
  """
  Clase derivada que representa un alimento de la cafetería
  """

  def __init__(self, nombre: str, precio: float, codigo: str, tipo: str, contiene_gluten: bool):
    super().__init__(nombre, precio, codigo)
    self.__tipo = tipo
    self.__contiene_gluten = contiene_gluten

  def get_tipo(self) -> str:
    return self.__tipo

  def contiene_gluten(self) -> bool:
    return self.__contiene_gluten

  def calcular_precio_final(self) -> float:
    precio_base = self.get_precio()
    if not self.__contiene_gluten:
      precio_base *= 1.5 # Si el alimento no contiene gluten, es más caro
    return precio_base

  def obtener_descripcion(self) -> float:
    gluten = "Contiene gluten" if self.__contiene_gluten else "No contiene gluten"
    return (f"Alimento: {self.get_nombre()} | "
            f"Tipo: {self.__tipo} | "
            f"{gluten} | "
             f"Precio: ${self.calcular_precio_final():.2f}")

class Pedido:
  """
  Clase que gestiona un pedido de un cliente
  """

  __contador_pedidos = 0
  __lock = threading.Lock()

  def __init__(self, cliente: str):

    with Pedido.__lock:
      Pedido.__contador_pedidos += 1
      self.__id_pedido = Pedido.__contador_pedidos

    self.__cliente = cliente
    self.__productos: List[Producto] = []
    self.__fecha_hora = datetime.now()
    self.__estado = "Pendiente"

  def get_id_pedido(self) -> int:
    return self.__id_pedido

  def get_cliente(self) -> str:
    return self.__cliente

  def get_estado(self) -> str:
    return self.__estado

  def get_productos(self) -> List[Producto]:
    return self.__productos.copy()

  def agregar_producto(self, producto: Producto):
    self.__productos.append(producto)
    print(f"[Pedido #{self.__id_pedido}] Se ha agregado: {producto.get_nombre()}")

  def calcular_total(self) -> float:
    return sum(producto.calcular_precio_final() for producto in self.__productos)

  def cambiar_estado(self, nuevo_estado: str):
    self.__estado = nuevo_estado
    print(f"[Pedido #{self.__id_pedido}] Estado actualizado: {nuevo_estado}")

  def obtener_resumen(self) -> str:
    resumen = f"\n{'='*60}\n"
    resumen += f"[Pedido #{self.__id_pedido}]\n"
    resumen += f"Cliente: {self.__cliente}\n"
    resumen += f"Fecha/Hora: {self.__fecha_hora.strftime('%Y-%m-%d %H:%M:%S')}\n"
    resumen += f"Estado: {self.__estado}\n"
    resumen += f"{'='*60}\n\n"
    resumen += "Productos:\n"

    for i, producto in enumerate(self.__productos, 1):
      resumen += f"{i}. {producto.obtener_descripcion()}\n"

    resumen += f"\n{'='*60}\n"
    resumen += f"Total: ${self.calcular_total():.2f}\n"
    resumen += f"{'='*60}\n"

    return resumen

class SistemaCafeteria:
  """
  Sistema principal que gestiona múltiples pedidos de forma concurrente.
  Implementa manejo de hilos para procesar pedidos en paralelo
  """

  def __init__(self):
    self.__pedidos: List[Pedido] = []
    self.__lock = threading.Lock()

  def procesar_pedido(self, pedido: Pedido):
    """
    Procesa un pedido de manera concurrente.
    Simula el tiempo de preparación y entrega del pedido.
    """

    print(f"[Pedido #{pedido.get_id_pedido()}] Preparando pedido...")

    pedido.cambiar_estado("En preparación")

    # Simula tiempo de preparación
    tiempo_preparacion = len(pedido.get_productos()) * 1.5
    time.sleep(tiempo_preparacion)

    pedido.cambiar_estado("Completado")

    with self.__lock:
      self.__pedidos.append(pedido)

    print(f"Pedido #{pedido.get_id_pedido()} completado.")

  def procesar_pedidos_concurrentes(self, pedidos: List[Pedido]):
    """
    Procesa múltiples pedidos de manera concurrente
    """

    print("\n" + "="*60)
    print(f"INICIANDO PROCESAMIENTO DE PEDIDOS")
    print("="*60 + "\n")

    threads = []

    # Crear hilo por cada pedido
    for pedido in pedidos:
          thread = threading.Thread(target=self.procesar_pedido, args=(pedido,))
          threads.append(thread)
          thread.start()

    for thread in threads:
      thread.join()

    print("\n" + "="*60)
    print("TODOS LOS PEDIDOS HAN SIDO PROCESADOS")
    print("="*60 + "\n")

  def obtener_pedidos(self) -> List[Pedido]:
    with self.__lock:
      return self.__pedidos.copy()

  def generar_reporte(self):
    print("\n" + "="*60)
    print("REPORTE DE PEDIDOS")
    print("="*60)

    with self.__lock:
        total_ventas = sum(pedido.calcular_total() for pedido in self.__pedidos)
        print(f"\nTotal de pedidos procesados: {len(self.__pedidos)}")
        print(f"Ventas totales: ${total_ventas:.2f}\n")

        for pedido in self.__pedidos:
          print(pedido.obtener_resumen())

# ---------------------------------------------------------------------------- #
#                               MÉTODO PRINCIPAL                               #
# ---------------------------------------------------------------------------- #
def main():
  """
  Función principal que demuestra el funcionamiento del sistema
  """
  print("\n" + "="*60)
  print("SISTEMA DE GESTIÓN DE PEDIDOS - CAFETERÍA")
  print("="*60 + "\n")

  # Crear instancia del sistema
  sistema = SistemaCafeteria()

  print(">>> CREANDO PRODUCTOS...")

  # Bedidas
  cafe_americano = Bebida("Café Americano", 2500, "001", "pequeño", "caliente")
  capuccino = Bebida("Café Americano", 2500, "002", "mediano", "caliente")
  ice_latte = Bebida("Café Americano", 3000, "003", "grande", "frío")
  jugo_naranja = Bebida("Jugo de Naranja", 3500, "004", "mediano", "frío")

  # Alimentos
  sandwich = Alimento("Sándwich Aliado", 2000, "005", "sandwich", False)
  muffin = Alimento("Muffin", 1500, "006", "pasteleria", True)
  croissant = Alimento("Croissant", 1500, "006", "pasteleria", False)
  kuchen_nuez = Alimento("Kuchen de Nuez", 2500, "007", "pasteleria", False)

  print(f"Productos creados exitosamente")

  # Simular pedidos
  print(">>> CREANDO PEDIDOS...")

  # Pedido 1
  pedido1 = Pedido("Juan Pérez")
  pedido1.agregar_producto(cafe_americano)
  pedido1.agregar_producto(croissant)

  # Pedido 2
  pedido2 = Pedido("María Rodríguez")
  pedido2.agregar_producto(jugo_naranja)
  pedido2.agregar_producto(kuchen_nuez)

  # Pedido 3
  pedido3 = Pedido("Carlos Gómez")
  pedido3.agregar_producto(capuccino)
  pedido3.agregar_producto(muffin)

  # Pedido 4
  pedido4 = Pedido("Ana López")
  pedido4.agregar_producto(ice_latte)
  pedido4.agregar_producto(sandwich)
  pedido4.agregar_producto(kuchen_nuez)

  print(f"Pedidos creados exitosamente")

  # Agrupar pedidos
  lista_pedidos = [pedido1, pedido2, pedido3, pedido4]
  sistema.procesar_pedidos_concurrentes(lista_pedidos)

  # Generar reporte
  sistema.generar_reporte()

  print("\n" + "="*60)
  print("="*60 + "\n")

  print("PROGRAMA FINALIZADO")

if __name__ == "__main__":
  main()
