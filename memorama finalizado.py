import random
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import mysql.connector

# Configuración de la Base de Datos (Ajusta si tienes contraseña en MySQL)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Por defecto en XAMPP es vacío
    'database': 'memorama'
}

TIEMPO_INICIAL = 60 

def conectar_bd():
    """Establece conexión con la base de datos MySQL"""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        print(f"Error de conexión a la BD: {err}")
        return None

def guardar_partida_bd(nombre, intentos, tiempo_usado):
    """Inserta una nueva partida en la tabla Puntaje"""
    conn = conectar_bd()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "INSERT INTO Puntaje (Nombre, Intentos, Tiempo) VALUES (%s, %s, %s)"
            cursor.execute(sql, (nombre, intentos, tiempo_usado))
            conn.commit()
            cursor.close()
            conn.close()
        except mysql.connector.Error as err:
            messagebox.showerror("Error BD", f"No se pudo guardar la partida: {err}")

class Carta:
    def __init__(self, valor):
        self.valor = valor
        self.volteada = False
        self.encontrada = False

    def voltear(self):
        self.volteada = not self.volteada

    def mostrar(self):
        if self.volteada or self.encontrada:
            return self.valor
        else:
            return "❓"

class Memorama:
    def __init__(self):
        emojis = ["🐱", "🐶", "🐸", "🐯", "🦊", "🐼", "🐨", "🦁"]
        pares = emojis * 2
        random.shuffle(pares)
        self.cartas = [Carta(e) for e in pares]
        self.seleccionadas = []
        self.parejas_encontradas = 0
        self.intentos = 0

    def seleccionar(self, indice):
        carta = self.cartas[indice]
        if carta.encontrada or carta.volteada:
            return
        carta.voltear()
        self.seleccionadas.append(indice)

    def verificar_pareja(self):
        if len(self.seleccionadas) == 2:
            i1, i2 = self.seleccionadas
            self.intentos += 1
            if self.cartas[i1].valor == self.cartas[i2].valor:
                self.cartas[i1].encontrada = True
                self.cartas[i2].encontrada = True
                self.parejas_encontradas += 1
            else:
                self.cartas[i1].voltear()
                self.cartas[i2].voltear()
            self.seleccionadas = []

    def juego_terminado(self):
        return self.parejas_encontradas == 8

class InterfazMemorama:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Memorama 🃏")
        
        self.nombre_jugador = ""
        self.pedir_nombre()

        self.tiempo_restante = TIEMPO_INICIAL
        self.timer_id = None
        self.bloqueado = False
        
        self.juego = Memorama()
        self.botones = []
        self.crear_interfaz()
        self.iniciar_cuenta_regresiva()

    def pedir_nombre(self):
        nombre = simpledialog.askstring("Jugador", "Ingresa tu nombre:", parent=self.ventana)
        if not nombre or nombre.strip() == "":
            self.nombre_jugador = "Jugador Anónimo"
        else:
            self.nombre_jugador = nombre.strip()

    def crear_interfaz(self):
        # Título y Jugador
        tk.Label(self.ventana, text=f"🃏 Memorama - Jugador: {self.nombre_jugador}", 
                 font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=4, pady=10)
        
        # Etiqueta de intentos
        self.label_intentos = tk.Label(self.ventana, 
                 text="Intentos: 0", font=("Arial", 12))
        self.label_intentos.grid(row=1, column=0, columnspan=2)

        # Etiqueta de cuenta regresiva
        self.label_tiempo = tk.Label(self.ventana, 
                 text=f"Tiempo: {self.tiempo_restante}s", font=("Arial", 12, "bold"), fg="red")
        self.label_tiempo.grid(row=1, column=2, columnspan=2)

        # Tablero de cartas
        for i in range(16):
            btn = tk.Button(self.ventana, text="❓", 
                          font=("Arial", 24), width=4, height=2,
                          command=lambda idx=i: self.al_clickear(idx))
            btn.grid(row=(i // 4) + 2, column=i % 4, padx=5, pady=5)
            self.botones.append(btn)

        # Panel inferior de controles
        frame_botones = tk.Frame(self.ventana)
        frame_botones.grid(row=6, column=0, columnspan=4, pady=10)

        btn_reiniciar = tk.Button(frame_botones, text="🔄 Reiniciar", font=("Arial", 10, "bold"),
                                  command=self.confirmar_reinicios)
        btn_reiniciar.pack(side="left", padx=5)

        btn_tabla = tk.Button(frame_botones, text="🏆 Top Puntajes", font=("Arial", 10, "bold"),
                              bg="#e1d5e7", command=self.mostrar_tabla_puntajes)
        btn_tabla.pack(side="left", padx=5)

        btn_salir = tk.Button(frame_botones, text="❌ Salir", font=("Arial", 10, "bold"),
                              bg="#ff6666", command=self.salir_juego)
        btn_salir.pack(side="right", padx=5)

    def iniciar_cuenta_regresiva(self):
        self.label_tiempo.config(text=f"Tiempo: {self.tiempo_restante}s")
        if self.tiempo_restante > 0:
            self.tiempo_restante -= 1
            self.timer_id = self.ventana.after(1000, self.iniciar_cuenta_regresiva)
        else:
            self.bloqueado = True
            respuesta = messagebox.askyesno("⌛ ¡Tiempo agotado!", 
                                            "¡Se acabó el tiempo! ¿Quieres intentarlo de nuevo?")
            if respuesta:
                self.reiniciar_juego()
            else:
                self.ventana.destroy()

    def detrener_cuenta_regresiva(self):
        if self.timer_id:
            self.ventana.after_cancel(self.timer_id)
            self.timer_id = None

    def al_clickear(self, indice):
        if self.bloqueado or len(self.juego.seleccionadas) >= 2:
            return

        self.juego.seleccionar(indice)
        self.actualizar_botones()

        if len(self.juego.seleccionadas) == 2:
            self.ventana.after(800, self.verificar)

    def verificar(self):
        self.juego.verificar_pareja()
        self.actualizar_botones()
        self.label_intentos.config(text=f"Intentos: {self.juego.intentos}")

        if self.juego.juego_terminado():
            self.detrener_cuenta_regresiva()
            tiempo_empleado = TIEMPO_INICIAL - self.tiempo_restante
            
            # Guardar resultados en la Base de Datos
            guardar_partida_bd(self.nombre_jugador, self.juego.intentos, tiempo_empleado)

            respuesta = messagebox.askyesno("🎉 ¡Ganaste!", 
                                            f"¡Felicidades {self.nombre_jugador}!\n"
                                            f"Intentos: {self.juego.intentos}\n"
                                            f"Tiempo empleado: {tiempo_empleado}s\n\n"
                                            f"¡Resultado guardado en la BD!\n"
                                            f"¿Quieres jugar otra vez?")
            if respuesta:
                self.reiniciar_juego()
            else:
                self.ventana.destroy()

    def actualizar_botones(self):
        for i, btn in enumerate(self.botones):
            btn.config(text=self.juego.cartas[i].mostrar())

    def confirmar_reinicios(self):
        if messagebox.askyesno("Reiniciar", "¿Deseas reiniciar la partida actual?"):
            self.reiniciar_juego()

    def reiniciar_juego(self):
        self.detrener_cuenta_regresiva()
        self.pedir_nombre()
        self.juego = Memorama()
        self.tiempo_restante = TIEMPO_INICIAL
        self.bloqueado = False
        self.label_intentos.config(text="Intentos: 0")
        self.actualizar_botones()
        self.iniciar_cuenta_regresiva()

    def mostrar_tabla_puntajes(self):
        """Abre una ventana emergente para mostrar los resultados almacenados en MySQL"""
        ventana_tabla = tk.Toplevel(self.ventana)
        ventana_tabla.title("🏆 Tabla de Puntajes")
        ventana_tabla.geometry("400x300")

        cols = ("Nombre", "Intentos", "Tiempo (s)")
        tabla = ttk.Treeview(ventana_tabla, columns=cols, show="headings")
        for col in cols:
            tabla.heading(col, text=col)
            tabla.column(col, width=120, anchor="center")
        
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        conn = conectar_bd()
        if conn:
            cursor = conn.cursor()
            # Ordenar por menos intentos y menor tiempo
            cursor.execute("SELECT Nombre, Intentos, Tiempo FROM Puntaje ORDER BY Intentos ASC, Tiempo ASC LIMIT 10")
            registros = cursor.fetchall()
            for reg in registros:
                tabla.insert("", "end", values=reg)
            cursor.close()
            conn.close()

    def salir_juego(self):
        if messagebox.askyesno("Salir", "¿Estás seguro de que quieres salir del juego?"):
            self.detrener_cuenta_regresiva()
            self.ventana.destroy()

# Arrancar el juego
if __name__ == "__main__":
    ventana = tk.Tk()
    app = InterfazMemorama(ventana)
    ventana.mainloop()