# -*- coding: utf-8 -*-
"""
Created on Tue Nov 4 13:00:58 2025

@author: maury
"""

import cv2                   # Biblioteca OpenCV para manipulación y visualización de imágenes/ventanas.
import matplotlib.pyplot as plt # Matplotlib para generar las gráficas.
import numpy as np           # NumPy para manipular arrays de datos (imágenes y gráficas).
import json                  # Módulo para parsear y manipular datos en formato JSON.
import serial                # Módulo para la comunicación con el puerto serial (PySerial).
from collections import deque # 'deque' (double-ended queue) para almacenar datos de forma eficiente, limitando su tamaño.

# --- Configuración del Puerto Serial ---
puerto = serial.Serial("COM3", 115200, timeout=1) # Abre el puerto serial.
                                                  # "COM3": Asegúrate de que este sea el puerto correcto.
                                                  # 115200: Velocidad de transmisión (baudrate). Debe coincidir con Arduino.
                                                  # timeout=1: Tiempo de espera para la lectura.

# --- Variables de Control y Dimensiones ---
transmita = False             # Bandera que controla si se deben leer y graficar los datos.
ancho = 800                   # Ancho de la ventana de visualización de OpenCV.
alto = 600                    # Alto de la ventana de visualización de OpenCV.

# --- Colas de Datos ---
# Deques para almacenar los valores de las gráficas. 'maxlen' limita el historial a 100 puntos.
valor1 = deque(maxlen=100)
valor2 = deque(maxlen=100)

# --- Configuración de Matplotlib ---
plt.ioff() # Desactiva el modo interactivo de Matplotlib. La gráfica se actualizará manualmente.

# Crea la figura principal y dos subgráficas (2 filas, 1 columna).
fig, (x1,x2) = plt.subplots(2,1, figsize=(8,6)) # figsize=(8,6) define el tamaño de la figura en pulgadas.
fig.subplots_adjust(hspace=0.4) # Ajusta el espacio vertical entre las subgráficas.

# --- Configuración del Eje Superior (valor1) ---
x1.set_title("valor1")
x1.set_ylim(0, 100)
x1.set_xlim(0, 100)
x1.set_ylabel("Valores")
x1.grid(True)

# --- Configuración del Eje Inferior (valor2) ---
x2.set_title("valor2")
x2.set_ylim(0, 100)
x2.set_xlim(0, 100)
x2.set_ylabel("Valores")
x2.grid(True)

# Inicializa las líneas de las gráficas. 'linea1' y 'linea2' son objetos de línea que se actualizarán.
linea1, = x1.plot([], [], color = 'red', linewidth = 2)
linea2, = x2.plot([], [], color = 'blue', linewidth = 2)

# --- Configuración de la Ventana Inicial de OpenCV ---
# Crea una imagen de fondo blanco con 3 canales (RGB/BGR).
fondo = np.ones((alto, ancho, 3), dtype=np.uint8) * 255
texto = "Presiona 'i' para iniciar, con 'o' para detener, 'q' para salir"

# Dibuja el texto de instrucciones en el centro de la imagen de fondo.
cv2.putText(fondo, texto, (50, alto//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

# Muestra la ventana de OpenCV inicial con las instrucciones.
cv2.imshow("Grafico", fondo)


while True:
    # 1. Manejo de Eventos de Teclado (OpenCV)
    key = cv2.waitKey(1) & 0xFF # Espera 1ms por una tecla. 0xFF asegura la compatibilidad.
    
    # Iniciar transmisión: Envía '1' al Arduino para cambiar el estado de la bandera (OFF -> ON).
    if key == ord('i'):
        transmita = True
        puerto.write(b'1')
        
    # Detener transmisión: Envía '1' al Arduino para cambiar el estado de la bandera (ON -> OFF).
    elif key == ord('o'):
        transmita = False
        puerto.write(b'1')
        
    # Salir: Rompe el bucle principal.
    elif key == ord('q'):
        break
        
    # 2. Lógica de Lectura y Graficación
    
    # Solo procede si la bandera está en True Y hay datos esperando en el puerto serial.
    if transmita and puerto.in_waiting:
        try:
            # Lee una línea completa del puerto serial (hasta el salto de línea \n)
            dato = puerto.readline().decode().strip() 
            if not dato:
                continue # Si la línea está vacía después de limpiar espacios, ignora.
                
            # Intenta parsear la cadena JSON a un diccionario de Python.
            datos = json.loads(dato)
            
            # Validación de la estructura JSON.
            if not isinstance(datos,dict) or "values" not in datos:
                continue # Ignora si no es un diccionario o no tiene la clave "values".
                
            valores = datos.get("values", [])
            
            # Validación del contenido de "values".
            if not isinstance(valores,(list,tuple)) or len(valores) != 2:
                continue # Ignora si no es una lista/tupla o no tiene exactamente 2 elementos.
                
            # Desempaqueta los valores.
            v1, v2 = valores
            
            # Agrega los nuevos valores a las colas (deques).
            valor1.append(v1)
            valor2.append(v2)
            
            # Actualiza los datos de las líneas de Matplotlib.
            # Los datos X son el índice (rango) de la longitud actual de la cola.
            linea1.set_data(range(len(valor1)), list(valor1))
            linea2.set_data(range(len(valor2)), list(valor2))
            
            # Renderiza la gráfica en el canvas de Matplotlib (no la muestra todavía).
            fig.canvas.draw()
            
            # Convierte la gráfica de Matplotlib a un array NumPy (imagen RGBA).
            img = np.array(fig.canvas.buffer_rgba())
            
            # Convierte el formato de color de RGBA (Matplotlib) a BGR (OpenCV).
            img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR) # Corregido: Debe ser RGBA2BGR para Matplotlib.
            
            # Redimensiona la imagen al tamaño de la ventana de OpenCV.
            img = cv2.resize(img, (ancho, alto))
            
            # Muestra la imagen (gráfica) en la ventana de OpenCV.
            cv2.imshow("Grafico", img)
            
        except Exception as e:
            # Manejo de errores (ej. JSON mal formado, datos no numéricos).
            print("Error",e)
            continue
            
    # 3. Lógica de Ventana Detenida
    # Si no está transmitiendo, asegura que la ventana de instrucciones se siga mostrando.
    elif not transmita:
        cv2.imshow("Grafico", fondo)

# --- Limpieza al Salir ---
cv2.destroyAllWindows() # Cierra todas las ventanas de OpenCV.
puerto.close()          # Cierra la conexión del puerto serial. 