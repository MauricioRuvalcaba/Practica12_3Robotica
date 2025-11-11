#include<ArduinoJson.h> // Incluye la librería para manejar la creación y serialización de objetos JSON.


bool ban = false; // Bandera de control booleana. Si es 'true', los datos JSON se envían.
                  // 'ban' es un nombre abreviado para "bandera" (flag).

void setup() {
  Serial.begin(115200); // Inicializa la comunicación serial a una velocidad de 115200 baudios.
                        // Esto debe coincidir con la configuración en tu script de Python.
}

void loop() {

  // Crea un buffer estático en la pila para el documento JSON.
  // StaticJsonDocument<100> es suficiente para los datos que se van a enviar: 
  // dos etiquetas ("Valor1", "Valor2") y dos valores (enteros).
  StaticJsonDocument<100>doc;
  

  // Verifica si la bandera de transmisión (ban) está activa.
  if(ban){

    // 1. Generación de datos simulados:
    int valor1 = random(1,100); // Genera un número entero aleatorio entre 1 y 99.
    int valor2 = random(1,100); // Genera otro número entero aleatorio entre 1 y 99.

    /*
     * En el código de Python, solo estás esperando un array de "values". 
     * Aunque se incluye "labels" aquí, se recomienda simplificar el objeto JSON
     * si solo necesitas los valores en Python.
     * El formato JSON actual es: {"labels": ["Valor1", "Valor2"], "values": [v1, v2]}
    */

    // 2. Construcción del objeto JSON:

    // Crea un array JSON anidado llamado "labels".
    JsonArray labels = doc.createNestedArray("labels");
    labels.add("Valor1"); // Agrega la etiqueta para el primer valor.
    labels.add("Valor2"); // Agrega la etiqueta para el segundo valor.

    // Crea un array JSON anidado llamado "values". (Este es el que usas en Python)
    JsonArray values = doc.createNestedArray("values");
    values.add(valor1); // Agrega el valor generado a "values".
    values.add(valor2); // Agrega el segundo valor generado a "values".

    // 3. Serialización y envío de datos:
    
    // Serializa el documento JSON y lo envía a través del puerto serial.
    // Esto genera una sola línea de texto sin salto de línea al final.
    serializeJson(doc,Serial); 
    Serial.println(); // Agrega un salto de línea (terminador '\n') después del JSON.
                      // ¡Esto es CRUCIAL! El código de Python usa readline() 
                      // para leer hasta encontrar este salto de línea.
  }

  // 4. Lógica de control de la bandera (activar/desactivar transmisión):
  
  // Verifica si hay datos disponibles para leer en el buffer serial (enviados desde Python).
  if (Serial.available()){
    char c = Serial.read(); // Lee el carácter entrante (solo el primero).

    // Si el carácter leído es '1':
    if(c == '1'){
      // Invierte el estado de la bandera. 
      // Si 'ban' era 'false', se vuelve 'true' (inicia transmisión).
      // Si 'ban' era 'true', se vuelve 'false' (detiene transmisión).
      ban = !ban;
    }
  }
  
  delay(1000); // Espera 1000 milisegundos (1 segundo) antes de repetir el loop.
              // Esto establece la frecuencia con la que se envían los datos (1 vez por segundo).
}