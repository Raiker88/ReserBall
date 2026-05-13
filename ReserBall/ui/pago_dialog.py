# Descripción:
# Este módulo define la ventana modal de resumen y pago
# simulado de ReserBall. Se muestra justo antes de confirmar
# una reserva y presenta al usuario un resumen con los datos
# introducidos, el precio según la modalidad elegida y una
# interfaz de pago decorativa.
#
# El pago no se procesa realmente: la aplicación informa al
# usuario de que abonará el importe al llegar a la instalación.
# La confirmación del diálogo dispara el guardado real de la
# reserva mediante el callback on_confirmar.

import tkinter as tk
from tkinter import ttk

# Importación de la paleta de colores compartida por toda la UI.
from ui.styles import (
    COLOR_PRIMARIO, COLOR_FONDO, COLOR_CARD, COLOR_BLANCO,
    COLOR_TEXTO, COLOR_TEXTO_CLARO, COLOR_BORDER, COLOR_EXITO, COLOR_SECUNDARIO
)

# Precio en euros por modalidad de juego.
# Se utiliza para calcular el importe total mostrado en el
# resumen antes de que el usuario confirme la reserva.

PRECIOS_MODALIDAD = {
    "Fútbol 5":  20,
    "Fútbol 7":  25,
    "Fútbol 11": 30,
}


class PagoDialog(tk.Toplevel):
    """
    Ventana modal de resumen y pago simulado.

    Muestra un resumen completo de la reserva junto con el precio
    correspondiente a la modalidad seleccionada. Incluye una
    interfaz decorativa de métodos de pago (tarjeta y Bizum).

    El pago no se procesa online: el usuario abona el importe
    directamente en la instalación. Al confirmar, se ejecuta
    el callback on_confirmar, que realiza el guardado definitivo
    de la reserva en el sistema.
    """

    def __init__(self, parent, fecha, campo, hora, nombre, telefono, modalidad, on_confirmar):
        """
        Inicializa el diálogo de pago.

        Parámetros:
            parent: ventana padre sobre la que se centra el diálogo.
            fecha (str): fecha de la reserva.
            campo (str): nombre del campo seleccionado.
            hora (str): franja horaria reservada.
            nombre (str): nombre del usuario.
            telefono (str): teléfono de contacto del usuario.
            modalidad (str): modalidad de juego seleccionada.
            on_confirmar (callable): función a ejecutar tras la
                confirmación del usuario para guardar la reserva.
        """
        super().__init__(parent)

        # Almacenamiento del callback para usarlo al confirmar.
        self.on_confirmar = on_confirmar

        # Cálculo del precio según la modalidad. Si la modalidad
        # no está en el diccionario, se aplica 20€ como valor base.
        precio = PRECIOS_MODALIDAD.get(modalidad, 20)

        # Configuración de la ventana modal.
        # grab_set impide la interacción con otras ventanas mientras
        # este diálogo esté abierto, comportamiento esperado en
        # flujos de confirmación críticos.

        self.title("ReserBall — Resumen y Pago")
        self.resizable(False, True)
        self.minsize(520, 600)
        self.maxsize(520, 860)
        self.configure(bg=COLOR_FONDO)
        self.grab_set()
        self.focus_set()

        # Construcción de la interfaz, centrado de la ventana y vinculación del evento de cierre al método de destrucción.
        self._construir_ui(fecha, campo, hora, nombre, telefono, modalidad, precio)
        self._centrar(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    def _centrar(self, parent):
        """
        Centra el diálogo sobre la ventana padre.

        Se calcula la posición absoluta del centro del padre en
        pantalla y se posiciona el diálogo de forma que quede
        centrado visualmente sobre él.
        """
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()

        # Posición del centro de la ventana padre.
        pw = parent.winfo_rootx() + parent.winfo_width() // 2
        ph = parent.winfo_rooty() + parent.winfo_height() // 2

        # Offset para que el diálogo quede centrado.
        x = pw - w // 2
        y = ph - h // 2

        self.geometry(f"+{x}+{y}")

    def _confirmar(self):
        """
        Ejecuta el flujo de confirmación de la reserva.

        Libera el bloqueo modal, cierra el diálogo y, tras una
        breve espera de 100ms, invoca el callback on_confirmar.

        El retardo con after(100) permite que Tkinter complete
        la destrucción visual del diálogo antes de ejecutar la
        lógica de guardado, evitando posibles conflictos visuales.
        """
        self.grab_release()
        self.destroy()
        self.master.after(100, self.on_confirmar)

    def _construir_ui(self, fecha, campo, hora, nombre, telefono, modalidad, precio):
        """
        Construye la interfaz completa del diálogo de pago.

        La interfaz se organiza en las siguientes secciones:
        - Cabecera con el branding de la aplicación.
        - Tarjeta de resumen con los datos de la reserva.
        - Selector decorativo de método de pago.
        - Campos de tarjeta bancaria (decorativos, no editables).
        - Nota informativa sobre el proceso de pago.
        - Botones de cancelar y confirmar.
        """

        # CABECERA
        # ──────────────────────────────────────────────────
        cab = tk.Frame(self, bg=COLOR_PRIMARIO)
        cab.pack(fill="x")

        tk.Frame(cab, bg="#172554", height=4).pack(fill="x")

        inner_cab = tk.Frame(cab, bg=COLOR_PRIMARIO, pady=16)
        inner_cab.pack(fill="x", padx=25)

        tk.Label(
            inner_cab,
            text="⚽  RESERBALL",
            font=("Segoe UI", 14, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO
        ).pack(side="left")

        tk.Label(
            inner_cab,
            text="Resumen y Pago",
            font=("Segoe UI", 9),
            bg=COLOR_PRIMARIO,
            fg="#94a3b8"
        ).pack(side="right")

        # TÍTULO DE SECCIÓN
        # ──────────────────────────────────────────────────
        tk.Label(
            self,
            text="📋  Resumen de tu reserva",
            font=("Segoe UI", 13, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_PRIMARIO
        ).pack(pady=(18, 4))

        tk.Frame(self, bg=COLOR_BORDER, height=1).pack(fill="x", padx=25, pady=(0, 14))

        # TARJETA DE RESUMEN
        # Muestra los datos de la reserva en filas etiqueta-valor generadas dinámicamente a partir de una lista de tuplas.
        # ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
        borde = tk.Frame(self, bg=COLOR_BORDER)
        borde.pack(fill="x", padx=25)

        card = tk.Frame(borde, bg=COLOR_CARD)
        card.pack(fill="x", padx=1, pady=1)

        # Acento de color en la parte superior de la tarjeta.
        tk.Frame(card, bg=COLOR_PRIMARIO, height=4).pack(fill="x")

        inner = tk.Frame(card, bg=COLOR_CARD, padx=22, pady=16)
        inner.pack(fill="x")

        # Filas de datos de la reserva.
        filas = [
            ("📅  Fecha",      fecha),
            ("🏟️  Campo",      campo),
            ("⚽  Modalidad",  modalidad),
            ("🕐  Hora",       hora),
            ("👤  Nombre",     nombre),
            ("📞  Teléfono",   telefono),
        ]

        for etiqueta, valor in filas:
            fila = tk.Frame(inner, bg=COLOR_CARD)
            fila.pack(fill="x", pady=4)

            tk.Label(
                fila,
                text=etiqueta,
                font=("Segoe UI", 9, "bold"),
                bg=COLOR_CARD,
                fg=COLOR_TEXTO_CLARO,
                width=14,
                anchor="w"
            ).pack(side="left")

            tk.Label(
                fila,
                text=valor,
                font=("Segoe UI", 10),
                bg=COLOR_CARD,
                fg=COLOR_TEXTO
            ).pack(side="left", padx=(8, 0))

        tk.Frame(inner, bg=COLOR_BORDER, height=1).pack(fill="x", pady=(10, 6))

        # Fila de precio total, destacada visualmente.
        fila_precio = tk.Frame(inner, bg=COLOR_CARD)
        fila_precio.pack(fill="x")

        tk.Label(
            fila_precio,
            text="💶  Total a pagar",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).pack(side="left")

        tk.Label(
            fila_precio,
            text=f"{precio}€",
            font=("Segoe UI", 16, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_PRIMARIO
        ).pack(side="right")

        # MÉTODOS DE PAGO (DECORATIVOS)
        # Se presenta al usuario la opción entre tarjeta y Bizum.
        # Los controles son funcionales visualmente pero el pago
        # no se procesa online, conforme a la nota informativa.
        # ──────────────────────────────────────────────────
        tk.Label(
            self,
            text="💳  Método de pago",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO
        ).pack(anchor="w", padx=25, pady=(16, 6))

        frame_metodos = tk.Frame(self, bg=COLOR_FONDO)
        frame_metodos.pack(fill="x", padx=25)

        # Variable compartida por los dos radiobuttons.
        self.metodo_var = tk.StringVar(value="tarjeta")

        # Opción: Tarjeta bancaria (seleccionada por defecto).
        card_tarjeta = tk.Frame(
            frame_metodos,
            bg=COLOR_CARD,
            highlightbackground=COLOR_PRIMARIO,
            highlightthickness=2
        )
        card_tarjeta.pack(side="left", fill="both", expand=True, padx=(0, 8))

        inner_t = tk.Frame(card_tarjeta, bg=COLOR_CARD, padx=14, pady=10)
        inner_t.pack()

        tk.Radiobutton(
            inner_t,
            text="",
            variable=self.metodo_var,
            value="tarjeta",
            bg=COLOR_CARD,
            activebackground=COLOR_CARD
        ).pack(side="left")

        tk.Label(inner_t, text="💳", font=("Segoe UI", 18), bg=COLOR_CARD).pack(side="left")

        tk.Label(
            inner_t,
            text="Tarjeta\nbancaria",
            font=("Segoe UI", 8, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO,
            justify="center"
        ).pack(side="left", padx=(6, 0))

        # Opción: Bizum.
        card_bizum = tk.Frame(
            frame_metodos,
            bg=COLOR_CARD,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1
        )
        card_bizum.pack(side="left", fill="both", expand=True)

        inner_b = tk.Frame(card_bizum, bg=COLOR_CARD, padx=14, pady=10)
        inner_b.pack()

        tk.Radiobutton(
            inner_b,
            text="",
            variable=self.metodo_var,
            value="bizum",
            bg=COLOR_CARD,
            activebackground=COLOR_CARD
        ).pack(side="left")

        tk.Label(inner_b, text="📱", font=("Segoe UI", 18), bg=COLOR_CARD).pack(side="left")

        tk.Label(
            inner_b,
            text="Bizum",
            font=("Segoe UI", 8, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO,
            justify="center"
        ).pack(side="left", padx=(6, 0))

        # CAMPOS DE TARJETA (DECORATIVOS)
        # Se muestran deshabilitados para reflejar la apariencia
        # de un formulario de pago real, pero sin funcionalidad.
        # ──────────────────────────────────────────────────
        frame_campos_pago = tk.Frame(self, bg=COLOR_FONDO)
        frame_campos_pago.pack(fill="x", padx=25, pady=(12, 0))

        tk.Label(
            frame_campos_pago,
            text="Número de tarjeta",
            font=("Segoe UI", 8),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_CLARO
        ).grid(row=0, column=0, sticky="w", pady=(0, 2))

        # Campo de número de tarjeta con valor enmascarado.
        entry_num = ttk.Entry(frame_campos_pago, width=28)
        entry_num.insert(0, "•••• •••• •••• ••••")
        entry_num.config(state="disabled")
        entry_num.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        frame_campos_pago.columnconfigure(0, weight=3)
        frame_campos_pago.columnconfigure(1, weight=1)

        # Subframe con los campos de caducidad y CVV en la misma fila.
        sub_frame = tk.Frame(frame_campos_pago, bg=COLOR_FONDO)
        sub_frame.grid(row=2, column=0, columnspan=2, sticky="ew")

        tk.Label(
            sub_frame,
            text="Caducidad",
            font=("Segoe UI", 8),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_CLARO
        ).pack(side="left")

        e_cad = ttk.Entry(sub_frame, width=8)
        e_cad.insert(0, "MM/AA")
        e_cad.config(state="disabled")
        e_cad.pack(side="left", padx=(4, 20))

        tk.Label(
            sub_frame,
            text="CVV",
            font=("Segoe UI", 8),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_CLARO
        ).pack(side="left")

        e_cvv = ttk.Entry(sub_frame, width=6)
        e_cvv.insert(0, "•••")
        e_cvv.config(state="disabled")
        e_cvv.pack(side="left", padx=(4, 0))

        # NOTA INFORMATIVA
        # Aclara al usuario que el pago se realiza en persona
        # y no se procesa a través de la aplicación.
        # ──────────────────────────────────────────────────
        tk.Label(
            self,
            text="ℹ️  El pago se procesará al llegar a la instalación.",
            font=("Segoe UI", 8, "italic"),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_CLARO
        ).pack(pady=(10, 0))

        # BOTONES DE ACCIÓN
        # ──────────────────────────────────────────────────
        frame_btns = tk.Frame(self, bg=COLOR_FONDO)
        frame_btns.pack(fill="x", padx=25, pady=(14, 20))

        # Botón cancelar: cierra el diálogo sin confirmar la reserva.
        btn_cancelar = tk.Button(
            frame_btns,
            text="✖  Cancelar",
            font=("Segoe UI", 10, "bold"),
            bg="#f1f5f9",
            fg=COLOR_TEXTO_CLARO,
            activebackground="#e2e8f0",
            relief="flat",
            padx=18,
            pady=10,
            cursor="hand2",
            command=self.destroy
        )
        btn_cancelar.pack(side="left", padx=(0, 10))

        # Botón confirmar: inicia el flujo de guardado de la reserva.
        btn_confirmar = tk.Button(
            frame_btns,
            text="✅  Confirmar y Pagar",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_EXITO,
            fg=COLOR_BLANCO,
            activebackground="#047857",
            relief="flat",
            padx=18,
            pady=10,
            cursor="hand2",
            command=self._confirmar
        )
        btn_confirmar.pack(side="right")

        # Efecto hover sobre el botón de confirmación.
        btn_confirmar.bind("<Enter>", lambda e: btn_confirmar.config(bg="#047857"))
        btn_confirmar.bind("<Leave>", lambda e: btn_confirmar.config(bg=COLOR_EXITO))