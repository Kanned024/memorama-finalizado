# Memorama 🃏

Juego de memoria (memorama) hecho en Python con interfaz gráfica en Tkinter y guardado de puntajes en una base de datos MySQL.

## Descripción

El jugador debe encontrar las 8 parejas de emojis ocultos en un tablero de 16 cartas, en el menor número de intentos y antes de que se acabe el tiempo (60 segundos). Al finalizar, el resultado (nombre, intentos y tiempo) se guarda automáticamente en una base de datos MySQL, y se puede consultar una tabla con los mejores puntajes.

## Tecnologías utilizadas

- **Python 3**
- **Tkinter** – interfaz gráfica
- **MySQL** (vía XAMPP) – almacenamiento de puntajes
- **mysql-connector-python** – conexión a la base de datos

## Estructura del proyecto

```
memorama-python/
├── memorama.py       # Código principal (lógica, clases y GUI)
├── requirements.txt  # Dependencias del proyecto
└── README.md
```

## Clases principales

- **`Carta`**: representa una carta individual del tablero (valor, si está volteada, si ya fue encontrada).
- **`Memorama`**: contiene la lógica del juego (barajar cartas, seleccionar, verificar parejas, saber si terminó).
- **`InterfazMemorama`**: maneja toda la interfaz gráfica con Tkinter (tablero, temporizador, ventanas emergentes, tabla de puntajes).

## Base de datos

Se necesita una base de datos MySQL llamada `memorama` con una tabla `Puntaje`:

```sql
CREATE DATABASE memorama;

USE memorama;

CREATE TABLE Puntaje (
    id INT AUTO_INCREMENT PRIMARY KEY,
    Nombre VARCHAR(100),
    Intentos INT,
    Tiempo INT
);
```

## Instalación y ejecución

1. Instala las dependencias:
   ```
   pip install -r requirements.txt
   ```
2. Levanta MySQL con XAMPP y crea la base de datos con el script de arriba.
3. Ajusta `DB_CONFIG` en `memorama.py` si tu usuario/contraseña de MySQL son distintos.
4. Ejecuta el juego:
   ```
   python memorama.py
   ```

## Autor

Proyecto desarrollado como tarea universitaria.
