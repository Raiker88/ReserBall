# Descripción:
# Este módulo define la pantalla de inicio de la aplicación
# ReserBall. Es la primera ventana que ve el usuario al
# ejecutar el programa y actúa como punto de entrada hacia
# las dos funcionalidades principales: explorar los campos
# disponibles o ir directamente al formulario de reserva.
#
# La clase HomeApp hereda de tk.Tk, siendo la ventana raíz
# del ciclo principal de la aplicación.

import tkinter as tk
import os
import sys
from PIL import Image, ImageTk

# Inicialización de la conexión con Firebase al arrancar la app.
from database.firestore_client import inicializar_firebase

# Importación del sistema de estilos y paleta visual compartida.
from ui.styles import (
    aplicar_estilos,
    COLOR_PRIMARIO, COLOR_SECUNDARIO, COLOR_FONDO, COLOR_CARD,
    COLOR_BLANCO, COLOR_TEXTO, COLOR_TEXTO_CLARO, COLOR_BORDER,
    COLOR_EXITO
)


def resource_path(relative_path):
    """
    Resuelve la ruta a un recurso estático de forma compatible con
    el entorno de desarrollo y con el ejecutable generado por PyInstaller.

    Cuando la aplicación se empaqueta con PyInstaller, los recursos
    se almacenan en una carpeta temporal accesible mediante
    sys._MEIPASS. En desarrollo se usa la ruta relativa habitual.

    Parámetros:
        relative_path (str): ruta relativa al recurso.

    Retorno:
        str: ruta absoluta al recurso.
    """
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class HomeApp(tk.Tk):
    """
    Ventana raíz de la aplicación ReserBall.

    Actúa como pantalla de inicio y gestiona la navegación hacia
    la vista de campos y el formulario de reserva. También se
    encarga de inicializar la conexión con Firebase y de aplicar
    el sistema de estilos visual de la aplicación.
    """

    def __init__(self):
        """
        Inicializa la ventana principal de inicio.

        Establece la conexión con Firebase, configura las
        propiedades visuales de la ventana y construye la
        interfaz gráfica de bienvenida.
        """
        super().__init__()

        # Intento de conexión con Firebase al arrancar.
        # El resultado se almacena para pasarlo a las ventanas
        # secundarias y que puedan operar en consecuencia.
        self.firebase_ok = inicializar_firebase()

        # Configuración general de la ventana raíz.
        # --------------------------------------------------------
        self.title("ReserBall — Inicio")
        self.geometry("1000x640")
        self.resizable(True, True)
        self.configure(bg=COLOR_PRIMARIO)

        # Carga del icono de la ventana. Si el recurso no está disponible, se registra el aviso sin interrumpir la app.
        try:
            self.iconbitmap(resource_path("logo_reserball.ico"))
        except Exception as e:
            print(f"[WARN] No se pudo cargar el icono: {e}")

        # Se fuerza el procesamiento de eventos pendientes antes de maximizar la ventana para evitar parpadeos visuales.
        self.update_idletasks()
        self.state("zoomed")

        # Aplicación del sistema de estilos visual y construcción
        # de la interfaz de usuario.
        aplicar_estilos(self)
        self._construir_ui()

        # Vinculación del evento de cierre al método personalizado.
        self.protocol("WM_DELETE_WINDOW", self._on_cerrar)

    def _on_cerrar(self):
        """Cierra la ventana raíz y finaliza la aplicación."""
        self.destroy()

    def _construir_ui(self):
        """
        Construye la interfaz visual completa de la pantalla de inicio.

        El layout se organiza en seis filas usando grid:
        - Fila 0: franja decorativa azul oscura superior.
        - Fila 1: línea blanca separadora.
        - Fila 2: cabecera con el título y subtítulo de la aplicación.
        - Fila 3: línea blanca separadora inferior.
        - Fila 4: área central expandible con la tarjeta de navegación.
        - Fila 5: footer con datos de contacto.
        """
        # Configuración del peso de filas para que solo la fila central (4) se expanda al redimensionar la ventana.
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=0)
        self.grid_rowconfigure(4, weight=1)
        self.grid_rowconfigure(5, weight=0)
        self.grid_columnconfigure(0, weight=1)

        # FRANJA DECORATIVA SUPERIOR
        # --------------------------------------------------------
        top = tk.Frame(self, bg="#172554", height=5)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)

        # LÍNEA BLANCA SUPERIOR
        # --------------------------------------------------------
        linea_top = tk.Frame(self, bg="white", height=25)
        linea_top.grid(row=1, column=0, sticky="ew")
        linea_top.grid_propagate(False)

        # CABECERA CON TÍTULO Y SUBTÍTULO
        # --------------------------------------------------------
        cabecera = tk.Frame(self, bg=COLOR_PRIMARIO)
        cabecera.grid(row=2, column=0, sticky="ew")

        tk.Label(
            cabecera,
            text="⚽  RESERBALL",
            font=("Segoe UI", 32, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO
        ).pack(anchor="center", pady=(20, 0))

        tk.Label(
            cabecera,
            text="Reserva tu campo de fútbol en Sevilla",
            font=("Segoe UI", 13),
            bg=COLOR_PRIMARIO,
            fg="#94a3b8"
        ).pack(anchor="center", pady=(6, 20))

        # LÍNEA BLANCA INFERIOR
        # --------------------------------------------------------
        linea_bot = tk.Frame(self, bg="white", height=25)
        linea_bot.grid(row=3, column=0, sticky="ew")
        linea_bot.grid_propagate(False)

        # ÁREA CENTRAL — TARJETA DE NAVEGACIÓN
        # La tarjeta se centra visualmente mediante place con
        # coordenadas relativas, independientemente del tamaño
        # de la ventana.
        # --------------------------------------------------------
        centro = tk.Frame(self, bg=COLOR_PRIMARIO)
        centro.grid(row=4, column=0, sticky="nsew")

        borde = tk.Frame(centro, bg=COLOR_BORDER)
        borde.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(borde, bg=COLOR_CARD)
        card.pack(padx=1, pady=1)

        tk.Label(
            card,
            text="¿Qué quieres hacer?",
            font=("Segoe UI", 15, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).pack(pady=(30, 8))

        tk.Label(
            card,
            text="Elige una opción para continuar",
            font=("Segoe UI", 10),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO_CLARO
        ).pack(pady=(0, 30))

        frame_btns = tk.Frame(card, bg=COLOR_CARD)
        frame_btns.pack(padx=50, pady=(0, 40))

        # BOTÓN VER CAMPOS
        # Se vincula el evento de clic al contenedor, al frame
        # interno y a todos sus hijos para garantizar que cualquier
        # área del botón sea clicable, no solo el fondo.
        # --------------------------------------------------------
        btn_campos = tk.Frame(frame_btns, bg=COLOR_EXITO, cursor="hand2")
        btn_campos.pack(side="left", padx=(0, 20))

        inner_campos = tk.Frame(btn_campos, bg=COLOR_EXITO, padx=30, pady=18)
        inner_campos.pack(padx=2, pady=2)

        tk.Label(
            inner_campos,
            text="🏟️",
            font=("Segoe UI", 26),
            bg=COLOR_EXITO,
            fg=COLOR_BLANCO
        ).pack()

        tk.Label(
            inner_campos,
            text="Ver Campos",
            font=("Segoe UI", 12, "bold"),
            bg=COLOR_EXITO,
            fg=COLOR_BLANCO
        ).pack(pady=(6, 2))

        tk.Label(
            inner_campos,
            text="Explora los centros\ndisponibles en Sevilla",
            font=("Segoe UI", 9),
            bg=COLOR_EXITO,
            fg="#d1fae5",
            justify="center"
        ).pack()

        btn_campos.bind("<Button-1>", lambda e: self._abrir_campos())
        inner_campos.bind("<Button-1>", lambda e: self._abrir_campos())
        for widget in inner_campos.winfo_children():
            widget.bind("<Button-1>", lambda e: self._abrir_campos())

        # BOTÓN RESERVAR AHORA
        # Misma estructura de vinculación de eventos que el botón
        # anterior para garantizar coherencia en la interacción.
        # --------------------------------------------------------
        btn_reservar = tk.Frame(frame_btns, bg=COLOR_SECUNDARIO, cursor="hand2")
        btn_reservar.pack(side="left")

        inner_reservar = tk.Frame(btn_reservar, bg=COLOR_SECUNDARIO, padx=30, pady=18)
        inner_reservar.pack(padx=2, pady=2)

        tk.Label(
            inner_reservar,
            text="📅",
            font=("Segoe UI", 26),
            bg=COLOR_SECUNDARIO,
            fg=COLOR_BLANCO
        ).pack()

        tk.Label(
            inner_reservar,
            text="Reservar Ahora",
            font=("Segoe UI", 12, "bold"),
            bg=COLOR_SECUNDARIO,
            fg=COLOR_BLANCO
        ).pack(pady=(6, 2))

        tk.Label(
            inner_reservar,
            text="Ir directamente al\nformulario de reserva",
            font=("Segoe UI", 9),
            bg=COLOR_SECUNDARIO,
            fg="#dbeafe",
            justify="center"
        ).pack()

        btn_reservar.bind("<Button-1>", lambda e: self._abrir_reserva())
        inner_reservar.bind("<Button-1>", lambda e: self._abrir_reserva())
        for widget in inner_reservar.winfo_children():
            widget.bind("<Button-1>", lambda e: self._abrir_reserva())

        # FOOTER — DATOS DE CONTACTO
        # Se genera dinámicamente a partir de una lista de tuplas
        # para mantener el código limpio y facilitar futuras
        # modificaciones en la información de contacto.
        # --------------------------------------------------------
        franja = tk.Frame(self, bg="#172554")
        franja.grid(row=5, column=0, sticky="ew")

        frame_datos = tk.Frame(franja, bg="#172554")
        frame_datos.pack(pady=14)

        datos = [
            ("📞", "655 899 249"),
            ("✉️", "soporte@reserball.com"),
            ("🕒", "Disponibilidad de reservas: Lun–Vie  ·  09:00 – 18:00"),
        ]

        for i, (icono, texto) in enumerate(datos):
            bloque = tk.Frame(frame_datos, bg="#172554")
            bloque.pack(side="left", padx=30)

            tk.Label(
                bloque,
                text=f"{icono}  {texto}",
                font=("Segoe UI", 9),
                bg="#172554",
                fg="#94a3b8"
            ).pack()

            # Separador vertical entre bloques de contacto,
            # excepto tras el último elemento.
            if i < len(datos) - 1:
                tk.Frame(
                    frame_datos,
                    bg="#334155",
                    width=1,
                    height=20
                ).pack(side="left", padx=30)

    # NAVEGACIÓN ENTRE VENTANAS
    # ──────────────────────────────────────────────────────

    def _abrir_campos(self):
        """
        Oculta la pantalla de inicio y abre la ventana principal
        de la aplicación en la pestaña de campos disponibles.

        La importación se realiza de forma diferida para evitar
        dependencias circulares entre módulos de la capa UI.
        """
        from ui.app import ReserBallApp
        self.withdraw()
        ReserBallApp(self.firebase_ok, campo_precargado=None, home=self)

    def _abrir_reserva(self, campo_precargado=None):
        """
        Oculta la pantalla de inicio y abre la ventana principal
        de la aplicación posicionándola directamente en la pestaña
        del formulario de reserva.

        Parámetros:
            campo_precargado (str | None): identificador del campo
                a preseleccionar en el formulario, si procede.

        La importación diferida evita importaciones circulares
        entre los módulos de la capa de presentación.
        """
        from ui.app import ReserBallApp
        self.withdraw()
        app = ReserBallApp(
            self.firebase_ok,
            campo_precargado=campo_precargado,
            home=self
        )
        app.notebook.select(1)