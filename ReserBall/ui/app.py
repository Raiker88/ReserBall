# Descripción:
# Este módulo define la ventana principal de la aplicación
# ReserBall. Desde aquí se construye la interfaz gráfica
# principal, organizada en pestañas, y se conectan las acciones
# del usuario con la lógica de negocio del sistema de reservas.
#
# La clase principal hereda de tk.Toplevel, lo que permite
# trabajar con esta ventana como una ventana secundaria o
# principal dentro del flujo de navegación de la aplicación.

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import Calendar
from datetime import datetime
from PIL import Image, ImageTk

# Importación de constantes globales de configuración:
from config.settings import CAMPOS, HORAS, COLORES_ESTADO

# Importación de funciones del servicio de reservas.
from services.reserva_service import (
    crear_reserva,
    cargar_reservas,
    cancelar_reserva_por_id,
    eliminar_reserva_por_id,
    comprobar_disponibilidad
)

# Importación de utilidades de validación.
# Se utilizan para verificar que los datos introducidos por el usuario
from utils.validators import (
    validar_campos_reserva,
    validar_fecha,
    validar_hora_no_pasada,
    validar_telefono
)

# Utilidad para obtener rutas correctas a recursos estáticos,
from utils.paths import resource_path
# Diálogo de autenticación para acceso al panel de administrador.
from ui.admin_dialog import mostrar_login_admin
# Diálogo de pago previo a la confirmación de la reserva.
from ui.pago_dialog import PagoDialog
# Constructor de la pestaña de visualización de campos.
from ui.campos import construir_tab_campos
# Importación del sistema de estilos y de la paleta visual
# empleada en toda la interfaz.
from ui.styles import (
    aplicar_estilos,
    COLOR_PRIMARIO, COLOR_FONDO, COLOR_CARD, COLOR_BLANCO,
    COLOR_TEXTO, COLOR_TEXTO_CLARO, COLOR_BORDER,
    COLOR_EXITO, COLOR_PELIGRO, COLOR_SECUNDARIO, COLORES_ESTADO
)

# Diccionarios auxiliares que se utiliza para mostrar fechas con
# formato más natural y adaptado al usuario final.
DIAS_ES = {
    "Monday": "Lunes", "Tuesday": "Martes", "Wednesday": "Miércoles",
    "Thursday": "Jueves", "Friday": "Viernes", "Saturday": "Sábado", "Sunday": "Domingo"
}

MESES_ES = {
    "January": "enero", "February": "febrero", "March": "marzo",
    "April": "abril", "May": "mayo", "June": "junio",
    "July": "julio", "August": "agosto", "September": "septiembre",
    "October": "octubre", "November": "noviembre", "December": "diciembre"
}

# Relación entre cada campo deportivo

MODALIDADES_CAMPO = {
    "Centro deportivo Antonio Álvarez (Tejares)": ["Fútbol 5"],
    "Centro Deportivo Vega de Triana": ["Fútbol 5", "Fútbol 7", "Fútbol 11"],
    "Centro deportivo Fútbol San Pablo": ["Fútbol 5", "Fútbol 7", "Fútbol 11"],
    "Centro deportivo Bermejales I": ["Fútbol 5"],
    "Centro deportivo Calavera": ["Fútbol 5", "Fútbol 7", "Fútbol 11"],
}

def fecha_en_espanol(dt=None):
    """
    Devuelve una fecha formateada en español.

    Si no se proporciona una fecha concreta, se utiliza la fecha
    y hora actuales del sistema. El resultado se devuelve en un
    formato legible para mostrarlo directamente en la interfaz.

    Parámetros:
        dt (datetime | None): fecha a formatear.

    Retorno:
        str: fecha en formato textual en español.
    """
    if dt is None:
        dt = datetime.now()

    return f"{DIAS_ES[dt.strftime('%A')]}, {dt.strftime('%d')} de {MESES_ES[dt.strftime('%B')]} de {dt.strftime('%Y')}"


class ReserBallApp(tk.Toplevel):
    """
    Ventana principal de la aplicación ReserBall.

    Esta clase construye la interfaz gráfica principal y gestiona
    la interacción del usuario con el sistema de reservas. Desde
    aquí se controlan las pestañas de consulta de campos, creación
    de reservas, atención al cliente y acceso al panel de
    administración.
    """

    def __init__(self, firebase_ok, campo_precargado=None, home=None, campos_win=None):
        """
        Inicializa la ventana principal de la aplicación.

        Parámetros:
            firebase_ok (bool): indica si la conexión con Firebase
                se ha establecido correctamente.
            campo_precargado (str | None): campo seleccionado
                previamente desde otra vista.
            home (tk.Widget | None): referencia a la ventana de
                inicio para poder restaurarla o cerrarla.
            campos_win (tk.Widget | None): referencia adicional a
                la ventana de campos, si existe.
        """
        super().__init__()

        # Estado interno de la aplicación.
        # Se almacenan referencias necesarias para la navegación
    
        self.firebase_ok = firebase_ok
        self.campo_precargado = campo_precargado
        self.home = home
        self.campos_win = campos_win
        self.admin_autenticado = False

        # Configuración general de la ventana principal.
        self.title("ReserBall — Reserva de Campos de Fútbol")
        self.geometry("1200x820")
        self.state("zoomed")
        self.minsize(900, 650)

        # Carga del icono de la aplicación.
        # Si el recurso no está disponible, se evita interrumpir la ejecución gracias al bloque try/except.
        try:
            _img = Image.open(resource_path("logo_reserball.png")).resize((32, 32), Image.LANCZOS)
            self._icon = ImageTk.PhotoImage(_img)
            self.iconphoto(True, self._icon)
        except Exception:
            pass

        # Aplicación del estilo visual común y vinculación del evento de cierre de ventana con el método personalizado.
        aplicar_estilos(self)
        self.protocol("WM_DELETE_WINDOW", self._on_cerrar)

        # Construcción de las distintas partes estructurales de la interfaz principal.
        self._construir_cabecera()
        self._construir_barra_volver()
        self._construir_pestanas()
        self._construir_barra_estado()

        # Si no hay conexión con Firebase, se informa al usuario mediante una advertencia y se actualiza la barra de estado.
        if not self.firebase_ok:
            messagebox.showwarning(
                "Sin conexión",
                "No se pudo conectar con Firebase.\nRevisa el archivo firebase_credentials.json"
            )
            self._actualizar_estado("⚠️  Sin conexión con Firebase", COLOR_PELIGRO)

    # CIERRE Y NAVEGACIÓN ENTRE VENTANAS
    # ──────────────────────────────────────────────────────────
    def _on_cerrar(self):
        """
        Cierra la ventana actual y, si existe una ventana de inicio
        asociada, también la cierra.

        Este comportamiento permite finalizar completamente el flujo
        de navegación cuando el usuario abandona la aplicación desde
        esta ventana.
        """
        self.destroy()
        if self.home:
            self.home.destroy()

    # CABECERA PRINCIPAL
    # ──────────────────────────────────────────────────────────
    def _construir_cabecera(self):
        """
        Construye la cabecera superior de la aplicación.

        La cabecera incluye:
        - Identidad visual de la aplicación.
        - Acceso oculto al panel de administración mediante doble clic.
        - Indicador visual del estado de conexión con Firebase.
        """
        cabecera = tk.Frame(self, bg=COLOR_PRIMARIO)
        cabecera.pack(fill="x")
        tk.Frame(cabecera, bg="#172554", height=4).pack(fill="x")

        contenido = tk.Frame(cabecera, bg=COLOR_PRIMARIO, pady=16)
        contenido.pack(fill="x", padx=30)

        frame_logo = tk.Frame(contenido, bg=COLOR_PRIMARIO)
        frame_logo.pack(side="left")

        # El balón funciona como elemento visual y como acceso oculto al login de administrador mediante doble clic.
        lbl_balon = tk.Label(
            frame_logo,
            text="⚽",
            font=("Segoe UI", 28),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO,
            cursor="hand2"
        )
        lbl_balon.pack(side="left", padx=(0, 12))
        lbl_balon.bind("<Double-Button-1>", lambda e: self._intentar_acceso_admin())

        frame_textos = tk.Frame(frame_logo, bg=COLOR_PRIMARIO)
        frame_textos.pack(side="left")

        tk.Label(
            frame_textos,
            text="RESERBALL",
            font=("Segoe UI", 22, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO
        ).pack(anchor="w")

        tk.Label(
            frame_textos,
            text="Sistema de reserva de campos de fútbol",
            font=("Segoe UI", 9),
            bg=COLOR_PRIMARIO,
            fg="#94a3b8"
        ).pack(anchor="w")

        frame_der = tk.Frame(contenido, bg=COLOR_PRIMARIO)
        frame_der.pack(side="right")

        # Se determina el color y el texto del indicador según la disponibilidad de la conexión con Firebase.
        estado_color = "#10b981" if self.firebase_ok else "#ef4444"
        estado_texto = "Firebase conectado" if self.firebase_ok else "Sin conexión"

        tk.Label(
            frame_der,
            text="●",
            font=("Segoe UI", 14),
            bg=COLOR_PRIMARIO,
            fg=estado_color
        ).pack(side="left", padx=(0, 6))

        tk.Label(
            frame_der,
            text=estado_texto,
            font=("Segoe UI", 9),
            bg=COLOR_PRIMARIO,
            fg="#94a3b8"
        ).pack(side="left")

    # ACCESO ADMINISTRATIVO
    # ──────────────────────────────────────────────────────────
    def _intentar_acceso_admin(self):
        """
        Gestiona el acceso al panel de administración.

        Si el usuario ya está autenticado, se abre directamente
        el panel. En caso contrario, se muestra el diálogo de login.
        """
        if self.admin_autenticado:
            self._abrir_panel_admin()
        else:
            mostrar_login_admin(self, None, on_exito=self._on_login_exito)

    def _on_login_exito(self):
        """
        Callback ejecutado tras una autenticación correcta.

        Marca la sesión administrativa como activa, actualiza la
        barra de estado y abre el panel de administración.
        """
        self.admin_autenticado = True
        self._actualizar_estado("🔐  Admin autenticado", "#10b981")
        self._abrir_panel_admin()

    def _abrir_panel_admin(self):
        """
        Abre una ventana independiente con el panel de administración.

        En esta ventana el administrador puede consultar, cancelar
        o eliminar reservas registradas en el sistema.
        """
        win = tk.Toplevel(self)
        win.title("ReserBall — Panel de Administración")
        win.geometry("1200x750")
        win.state("zoomed")
        win.configure(bg=COLOR_FONDO)

        # Carga del icono específico del panel administrativo.
        try:
            _img = Image.open(resource_path("logo_reserball.png")).resize((32, 32), Image.LANCZOS)
            win._icon = ImageTk.PhotoImage(_img)
            win.iconphoto(True, win._icon)
        except Exception:
            pass

        aplicar_estilos(win)

        cab = tk.Frame(win, bg=COLOR_PRIMARIO)
        cab.pack(fill="x")
        tk.Frame(cab, bg="#172554", height=4).pack(fill="x")

        contenido_cab = tk.Frame(cab, bg=COLOR_PRIMARIO, pady=12)
        contenido_cab.pack(fill="x", padx=30)

        tk.Label(
            contenido_cab,
            text="⚙️  Panel de Administración",
            font=("Segoe UI", 16, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO
        ).pack(side="left")

        # Etiqueta usada como botón de cierre del panel.
        btn_cerrar = tk.Label(
            contenido_cab,
            text="✕  Cerrar",
            font=("Segoe UI", 9),
            bg=COLOR_PRIMARIO,
            fg="#94a3b8",
            cursor="hand2"
        )
        btn_cerrar.pack(side="right")
        btn_cerrar.bind("<Button-1>", lambda e: win.destroy())
        btn_cerrar.bind("<Enter>", lambda e: btn_cerrar.config(fg=COLOR_BLANCO))
        btn_cerrar.bind("<Leave>", lambda e: btn_cerrar.config(fg="#94a3b8"))

        # Construcción del contenido del panel administrativo.
        self._construir_tab_admin(win)

    # BARRA DE RETORNO
    # ──────────────────────────────────────────────────────────
    def _construir_barra_volver(self):
        """
        Construye una barra superior secundaria con un control
        para volver a la ventana de inicio.
        """
        barra = tk.Frame(self, bg="#172554", pady=5)
        barra.pack(fill="x")

        btn = tk.Label(
            barra,
            text="  ◀  Volver",
            font=("Segoe UI", 9, "bold"),
            bg="#172554",
            fg="#94a3b8",
            cursor="hand2",
            padx=8,
            pady=2
        )
        btn.pack(side="left", padx=(8, 0))
        btn.bind("<Button-1>", lambda e: self._volver_al_home())
        btn.bind("<Enter>", lambda e: btn.config(fg=COLOR_BLANCO))
        btn.bind("<Leave>", lambda e: btn.config(fg="#94a3b8"))

    def _volver_al_home(self):
        """
        Cierra la ventana actual y vuelve a mostrar la ventana
        principal de inicio si existe una referencia a ella.
        """
        self.destroy()
        if self.home:
            self.home.deiconify()
            self.home.state("zoomed")

    # BARRA DE ESTADO
    # ──────────────────────────────────────────────────────────
    def _construir_barra_estado(self):
        """
        Construye la barra de estado inferior.

        Esta barra muestra mensajes informativos sobre el estado
        actual de la aplicación y la fecha actual en formato español.
        """
        barra = tk.Frame(self, bg=COLOR_PRIMARIO, height=28)
        barra.pack(fill="x", side="bottom")
        barra.pack_propagate(False)

        self.label_estado = tk.Label(
            barra,
            text="✓  Aplicación lista",
            font=("Segoe UI", 8),
            bg=COLOR_PRIMARIO,
            fg="#94a3b8"
        )
        self.label_estado.pack(side="left", padx=15)

        tk.Label(
            barra,
            text=f"ReserBall  •  {fecha_en_espanol()}",
            font=("Segoe UI", 8),
            bg=COLOR_PRIMARIO,
            fg="#475569"
        ).pack(side="right", padx=15)

    def _actualizar_estado(self, texto, color="#94a3b8"):
        """
        Actualiza el texto y el color del mensaje mostrado en la
        barra de estado inferior.
        """
        self.label_estado.config(text=texto, fg=color)

    # SISTEMA DE PESTAÑAS
    # ──────────────────────────────────────────────────────────
    def _construir_pestanas(self):
        """
        Crea el contenedor de pestañas principal de la aplicación.

        Se añaden tres áreas funcionales:
        - Consulta de campos disponibles.
        - Formulario de creación de reservas.
        - Información de atención al cliente.
        """
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        tab_campos = ttk.Frame(self.notebook)
        self.notebook.add(tab_campos, text="  🏟️  Campos  ")
        construir_tab_campos(tab_campos, on_reservar=self._ir_a_reservar_desde_campo)

        tab_reservar = ttk.Frame(self.notebook)
        self.notebook.add(tab_reservar, text="  📅  Reservar Campo  ")
        self._construir_tab_reservar(tab_reservar)

        tab_atencion = ttk.Frame(self.notebook)
        self.notebook.add(tab_atencion, text="  📞  Atención al Cliente  ")
        self._construir_tab_atencion(tab_atencion)

        # Si la ventana se abrió desde la selección de un campo,
        # se activa directamente la pestaña de reserva.
        if self.campo_precargado:
            self.notebook.select(1)

    def _ir_a_reservar_desde_campo(self, campo_id):
        """
        Recibe el identificador de un campo seleccionado desde la
        pestaña de campos, actualiza la modalidad disponible y
        desplaza al usuario a la pestaña de reserva.
        """
        self.campo_var.set(campo_id)
        self._actualizar_modalidades(campo_id)
        self.notebook.select(1)

    def _crear_card(self, parent, padx=0, pady=0, fill="x", expand=False):
        """
        Crea un contenedor visual tipo tarjeta con borde exterior.

        Este método reutilizable permite mantener consistencia
        visual en distintas secciones de la interfaz.

        Parámetros:
            parent: contenedor padre.
            padx, pady: márgenes externos.
            fill: comportamiento de expansión horizontal/vertical.
            expand: si el contenedor debe expandirse.

        Retorno:
            tk.Frame: frame interno de la tarjeta.
        """
        borde = tk.Frame(parent, bg=COLOR_BORDER)
        borde.pack(fill=fill, expand=expand, padx=padx, pady=pady)

        card = tk.Frame(borde, bg=COLOR_CARD)
        card.pack(fill=fill, expand=expand, padx=1, pady=1)
        return card

    # PESTAÑA DE RESERVA
    # ──────────────────────────────────────────────────────────
    def _construir_tab_reservar(self, parent):
        """
        Construye la pestaña destinada a la creación de nuevas
        reservas por parte del usuario.

        La interfaz se organiza en dos columnas:
        - Columna izquierda: selección de fecha.
        - Columna derecha: selección de campo, modalidad, hora
          y datos personales del usuario.
        """
        header = tk.Frame(parent, bg=COLOR_FONDO)
        header.pack(fill="x", padx=30, pady=(20, 5))

        tk.Label(
            header,
            text="📅  Nueva Reserva",
            font=("Segoe UI", 16, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_PRIMARIO
        ).pack(side="left")

        ttk.Label(
            header,
            text=f"Hoy: {fecha_en_espanol()}",
            style="Subtitulo.TLabel"
        ).pack(side="right")

        tk.Frame(parent, bg=COLOR_BORDER, height=1).pack(fill="x", padx=30, pady=(0, 20))

        frame_dos_col = tk.Frame(parent, bg=COLOR_FONDO)
        frame_dos_col.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        # Columna izquierda: calendario para la selección de fecha.
        col_izq = tk.Frame(frame_dos_col, bg=COLOR_FONDO)
        col_izq.pack(side="left", fill="y", padx=(0, 15))

        card_cal = self._crear_card(col_izq)

        tk.Label(
            card_cal,
            text="  📆  Selecciona la fecha",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO,
            anchor="w",
            pady=10
        ).pack(fill="x")

        self.cal = Calendar(
            card_cal,
            date_pattern="yyyy-mm-dd",
            font="Arial 10",
            headersbackground=COLOR_PRIMARIO,
            headersforeground=COLOR_BLANCO,
            selectbackground=COLOR_SECUNDARIO,
            selectforeground=COLOR_BLANCO,
            normalbackground=COLOR_CARD,
            weekendbackground="#f8fafc",
            othermonthbackground="#f1f5f9",
            bordercolor=COLOR_BORDER,
            cursor="hand2"
        )
        self.cal.pack(padx=15, pady=15)

        # Columna derecha: formulario de reserva y datos del usuario.
        col_der = tk.Frame(frame_dos_col, bg=COLOR_FONDO)
        col_der.pack(side="left", fill="both", expand=True)

        # Sección: Campo y hora
        # ---------------------------
        card_ch = self._crear_card(col_der, pady=(0, 12))

        tk.Label(
            card_ch,
            text="  🏟️  Campo y Hora",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO,
            anchor="w",
            pady=10
        ).pack(fill="x")

        form_ch = tk.Frame(card_ch, bg=COLOR_CARD, padx=20, pady=15)
        form_ch.pack(fill="x")

        tk.Label(
            form_ch,
            text="Campo:",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).grid(row=0, column=0, sticky="w", pady=6)

        # Selector del campo deportivo.
        self.campo_var = tk.StringVar()
        self.combo_campo = ttk.Combobox(
            form_ch,
            textvariable=self.campo_var,
            values=CAMPOS,
            state="readonly",
            width=30
        )
        self.combo_campo.grid(row=0, column=1, padx=(15, 0), pady=6, sticky="w")
        self.combo_campo.bind("<<ComboboxSelected>>", self._al_cambiar_campo)

        # Si el usuario procede de la pestaña de campos, se carga automáticamente el campo previamente seleccionado.
        if self.campo_precargado:
            self.campo_var.set(self.campo_precargado)

        tk.Label(
            form_ch,
            text="Modalidad:",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).grid(row=1, column=0, sticky="w", pady=6)

        # Selector de modalidad condicionado por el campo.
        self.modalidad_var = tk.StringVar()
        self.combo_modalidad = ttk.Combobox(
            form_ch,
            textvariable=self.modalidad_var,
            values=[],
            state="readonly",
            width=30
        )
        self.combo_modalidad.grid(row=1, column=1, padx=(15, 0), pady=6, sticky="w")

        if self.campo_precargado:
            self._actualizar_modalidades(self.campo_precargado)

        tk.Label(
            form_ch,
            text="Hora:",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).grid(row=2, column=0, sticky="w", pady=6)

        # Selector de franja horaria.
        self.hora_var = tk.StringVar()
        ttk.Combobox(
            form_ch,
            textvariable=self.hora_var,
            values=HORAS,
            state="readonly",
            width=30
        ).grid(row=2, column=1, padx=(15, 0), pady=6, sticky="w")

        # Sección: Datos personales
        # ---------------------------
        card_datos = self._crear_card(col_der, pady=(0, 12))

        tk.Label(
            card_datos,
            text="  👤  Tus Datos",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO,
            anchor="w",
            pady=10
        ).pack(fill="x")

        form_datos = tk.Frame(card_datos, bg=COLOR_CARD, padx=20, pady=15)
        form_datos.pack(fill="x")

        tk.Label(
            form_datos,
            text="Nombre:",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).grid(row=0, column=0, sticky="w", pady=6)

        self.nombre_entry = ttk.Entry(form_datos, width=32)
        self.nombre_entry.grid(row=0, column=1, padx=(15, 0), pady=6)

        tk.Label(
            form_datos,
            text="Teléfono:",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).grid(row=1, column=0, sticky="w", pady=6)

        self.tel_entry = ttk.Entry(form_datos, width=32)
        self.tel_entry.grid(row=1, column=1, padx=(15, 0), pady=6)

        # Botón principal que inicia el proceso de validación, pago y creación definitiva de la reserva.
        btn_frame = tk.Frame(col_der, bg=COLOR_FONDO)
        btn_frame.pack(fill="x")

        ttk.Button(
            btn_frame,
            text="✅   CONFIRMAR RESERVA",
            style="Primario.TButton",
            command=self._accion_reservar
        ).pack(fill="x", ipady=6)

    # PANEL DE ADMINISTRACIÓN
    # ──────────────────────────────────────────────────────────
    def _construir_tab_admin(self, parent):
        """
        Construye la interfaz del panel de administración.

        Este panel permite:
        - Filtrar reservas por campo.
        - Cargar reservas desde Firebase.
        - Visualizar métricas resumidas.
        - Consultar reservas en una tabla.
        - Cancelar o eliminar reservas seleccionadas.
        """
        header = tk.Frame(parent, bg=COLOR_FONDO)
        header.pack(fill="x", padx=30, pady=(20, 5))

        tk.Label(
            header,
            text="⚙️  Panel de Administración",
            font=("Segoe UI", 16, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_PRIMARIO
        ).pack(side="left")

        frame_ctrl = tk.Frame(header, bg=COLOR_FONDO)
        frame_ctrl.pack(side="right")

        tk.Label(
            frame_ctrl,
            text="Campo:",
            font=("Segoe UI", 9),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_CLARO
        ).pack(side="left", padx=(0, 4))

        # Selector de filtro para mostrar reservas de un campo concreto o de todos los campos.
        self.filtro_campo_var = tk.StringVar(value="Todos")
        ttk.Combobox(
            frame_ctrl,
            textvariable=self.filtro_campo_var,
            values=["Todos"] + CAMPOS,
            state="readonly",
            width=20
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            frame_ctrl,
            text="🔄  Cargar Reservas",
            style="Info.TButton",
            command=self._accion_cargar_reservas
        ).pack(side="left")

        tk.Frame(parent, bg=COLOR_BORDER, height=1).pack(fill="x", padx=30, pady=(5, 15))

        # Indicadores KPI para mostrar totales y estados principales.
        frame_kpis = tk.Frame(parent, bg=COLOR_FONDO)
        frame_kpis.pack(fill="x", padx=30, pady=(0, 15))

        self.kpi_total = self._crear_kpi(frame_kpis, "TOTAL", "0", COLOR_PRIMARIO, ultimo=False)
        self.kpi_pend = self._crear_kpi(frame_kpis, "PENDIENTES", "0", "#059669", ultimo=False)
        self.kpi_cancel = self._crear_kpi(frame_kpis, "CANCELADAS", "0", "#dc2626", ultimo=False)
        self.kpi_compl = self._crear_kpi(frame_kpis, "COMPLETADAS", "0", "#2563eb", ultimo=True)

        # Botones de acción sobre la reserva seleccionada.
        frame_botones = tk.Frame(parent, bg=COLOR_FONDO)
        frame_botones.pack(fill="x", padx=30, pady=(0, 15), side="bottom")

        ttk.Button(
            frame_botones,
            text="❌   Cancelar Reserva",
            style="Peligro.TButton",
            command=self._accion_cancelar
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            frame_botones,
            text="🗑️   Eliminar Permanentemente",
            style="Secundario.TButton",
            command=self._accion_eliminar
        ).pack(side="left")

        self.label_total = tk.Label(
            frame_botones,
            text="",
            font=("Segoe UI", 9),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO_CLARO
        )
        self.label_total.pack(side="right")

        # Tabla principal para listar reservas.
        frame_tabla = tk.Frame(parent, bg=COLOR_FONDO)
        frame_tabla.pack(fill="both", expand=True, padx=30, pady=(0, 5))

        borde_tabla = tk.Frame(frame_tabla, bg=COLOR_BORDER)
        borde_tabla.pack(fill="both", expand=True)

        inner = tk.Frame(borde_tabla, bg=COLOR_CARD)
        inner.pack(fill="both", expand=True, padx=1, pady=1)

        cols = ("id", "Fecha", "Campo", "Modalidad", "Hora", "Nombre", "Teléfono", "Estado", "Registrado")
        self.tabla = ttk.Treeview(inner, columns=cols, show="headings", height=13)

        # Definición del ancho de cada columna.
        anchos = {
            "id": 0,
            "Fecha": 95,
            "Campo": 175,
            "Modalidad": 85,
            "Hora": 65,
            "Nombre": 140,
            "Teléfono": 100,
            "Estado": 90,
            "Registrado": 140,
        }

        for col in cols:
            self.tabla.heading(col, text=col if col != "id" else "")
            self.tabla.column(
                col,
                width=anchos[col],
                anchor="center",
                minwidth=0 if col == "id" else 40,
                stretch=False if col == "id" else True
            )

        # Configuración de colores por estado para facilitar la interpretación visual de cada reserva.
        for estado, color in COLORES_ESTADO.items():
            self.tabla.tag_configure(estado, background=color)

        scrollbar = ttk.Scrollbar(inner, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _crear_kpi(self, parent, titulo, valor, color, ultimo=False):
        """
        Crea una tarjeta KPI reutilizable para mostrar indicadores.

        Parámetros:
            parent: contenedor padre.
            titulo (str): texto descriptivo del indicador.
            valor (str): valor numérico inicial.
            color (str): color principal del indicador.
            ultimo (bool): indica si es la última tarjeta para
                ajustar el margen derecho.

        Retorno:
            tk.Label: referencia a la etiqueta del valor, útil para
            actualizar el KPI posteriormente.
        """
        padx = (0, 0) if ultimo else (0, 10)

        borde = tk.Frame(parent, bg=COLOR_BORDER)
        borde.pack(side="left", fill="both", expand=True, padx=padx)

        card = tk.Frame(borde, bg=COLOR_CARD)
        card.pack(fill="both", expand=True, padx=1, pady=1)

        tk.Frame(card, bg=color, height=4).pack(fill="x")

        inner = tk.Frame(card, bg=COLOR_CARD, padx=18, pady=12)
        inner.pack(fill="both", expand=True)

        lbl_num = tk.Label(inner, text=valor, font=("Segoe UI", 28, "bold"), bg=COLOR_CARD, fg=color)
        lbl_num.pack(anchor="w")

        tk.Label(
            inner,
            text=titulo,
            font=("Segoe UI", 8, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO_CLARO
        ).pack(anchor="w")

        return lbl_num

    def _actualizar_kpis(self, reservas):
        """
        Recalcula y actualiza los indicadores del panel de
        administración a partir del listado de reservas cargadas.
        """
        self.kpi_total.config(text=str(len(reservas)))
        self.kpi_pend.config(text=str(sum(1 for r in reservas if r["estado"] == "pendiente")))
        self.kpi_cancel.config(text=str(sum(1 for r in reservas if r["estado"] == "cancelada")))
        self.kpi_compl.config(text=str(sum(1 for r in reservas if r["estado"] == "completada")))

    # PESTAÑA DE ATENCIÓN AL CLIENTE
    # ──────────────────────────────────────────────────────────
    def _construir_tab_atencion(self, parent):
        """
        Construye la pestaña de atención al cliente.

        Esta pestaña ofrece información de contacto y orienta al
        usuario sobre cuándo debe contactar con soporte y qué datos
        debe tener preparados para resolver incidencias.
        """
        header = tk.Frame(parent, bg=COLOR_FONDO)
        header.pack(fill="x", padx=30, pady=(20, 5))

        tk.Label(
            header,
            text="📞  Atención al Cliente",
            font=("Segoe UI", 16, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_PRIMARIO
        ).pack(side="left")

        tk.Frame(parent, bg=COLOR_BORDER, height=1).pack(fill="x", padx=30, pady=(5, 20))

        contenedor = tk.Frame(parent, bg=COLOR_FONDO)
        contenedor.pack(fill="both", expand=True, padx=30)

        frame_tarjetas = tk.Frame(contenedor, bg=COLOR_FONDO)
        frame_tarjetas.pack(fill="x", pady=(0, 20))

        # Tarjetas resumen con los principales medios de contacto.
        self._tarjeta_contacto(frame_tarjetas, "📞", "Teléfono", "655 899 249", COLOR_EXITO, ultimo=False)
        self._tarjeta_contacto(frame_tarjetas, "✉️", "Correo", "soportereserball@gmail.com", COLOR_SECUNDARIO, ultimo=False)
        self._tarjeta_contacto(frame_tarjetas, "🕒", "Horario atención", "Lun–Vie  ·  09:00 – 18:00", COLOR_PRIMARIO, ultimo=True)

        card_ayuda = self._crear_card(contenedor, pady=(0, 15))

        tk.Label(
            card_ayuda,
            text="  ❓  ¿Cuándo debes contactarnos?",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_BLANCO,
            anchor="w",
            pady=10
        ).pack(fill="x")

        frame_ayuda = tk.Frame(card_ayuda, bg=COLOR_CARD, padx=25, pady=20)
        frame_ayuda.pack(fill="x")

        tk.Label(
            frame_ayuda,
            text="Ponte en contacto si necesitas modificar o corregir una reserva ya realizada.\nTen a mano los siguientes datos:",
            font=("Segoe UI", 10),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO_CLARO,
            justify="left",
            wraplength=700
        ).pack(anchor="w", pady=(0, 12))

        # Lista de información necesaria para que soporte pueda
        # localizar e identificar la reserva del usuario.
        for item in [
            "Fecha de la reserva",
            "Campo reservado",
            "Hora seleccionada",
            "Nombre y teléfono usados en la reserva"
        ]:
            fila = tk.Frame(frame_ayuda, bg=COLOR_CARD)
            fila.pack(anchor="w", pady=3)
            tk.Label(fila, text="▸", font=("Segoe UI", 11), bg=COLOR_CARD, fg=COLOR_SECUNDARIO).pack(side="left")
            tk.Label(fila, text=f"  {item}", font=("Segoe UI", 10), bg=COLOR_CARD, fg=COLOR_TEXTO).pack(side="left")

    def _tarjeta_contacto(self, parent, icono, titulo, valor, color, ultimo=False):
        """
        Crea una tarjeta informativa reutilizable para mostrar
        datos de contacto o información resumida.

        Parámetros:
            parent: contenedor padre.
            icono (str): icono representativo.
            titulo (str): etiqueta descriptiva.
            valor (str): valor mostrado al usuario.
            color (str): color decorativo superior.
            ultimo (bool): indica si es la última tarjeta para
                ajustar separación.
        """
        padx = (0, 0) if ultimo else (0, 12)

        borde = tk.Frame(parent, bg=COLOR_BORDER)
        borde.pack(side="left", fill="both", expand=True, padx=padx)

        card = tk.Frame(borde, bg=COLOR_CARD)
        card.pack(fill="both", expand=True, padx=1, pady=1)

        tk.Frame(card, bg=color, height=4).pack(fill="x")

        inner = tk.Frame(card, bg=COLOR_CARD, padx=20, pady=16)
        inner.pack(fill="both")

        tk.Label(inner, text=icono, font=("Segoe UI", 22), bg=COLOR_CARD).pack(anchor="w")

        tk.Label(
            inner,
            text=titulo,
            font=("Segoe UI", 8, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO_CLARO
        ).pack(anchor="w", pady=(4, 2))

        tk.Label(
            inner,
            text=valor,
            font=("Segoe UI", 11, "bold"),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO
        ).pack(anchor="w")

    # GESTIÓN DINÁMICA DE MODALIDADES
    # ──────────────────────────────────────────────────────────
    def _al_cambiar_campo(self, event=None):
        """
        Evento asociado al cambio de campo en el selector.

        Cuando el usuario cambia el campo, se actualiza la lista
        de modalidades disponibles para ese campo concreto.
        """
        self._actualizar_modalidades(self.campo_var.get())

    def _actualizar_modalidades(self, campo):
        """
        Actualiza las modalidades de juego según el campo
        seleccionado.

        Si el campo no se encuentra en el diccionario de
        modalidades, se asigna por defecto la modalidad Fútbol 5.
        """
        modalidades = MODALIDADES_CAMPO.get(campo, ["Fútbol 5"])
        self.combo_modalidad.config(values=modalidades)
        self.modalidad_var.set(modalidades[0])

    # ACCIÓN DE RESERVA
    # ──────────────────────────────────────────────────────────
    def _accion_reservar(self):
        """
        Gestiona el flujo completo de creación de una reserva.

        El proceso incluye:
        1. Captura de datos del formulario.
        2. Validación de campos.
        3. Comprobación de disponibilidad.
        4. Apertura del diálogo de pago.
        5. Confirmación y guardado definitivo de la reserva.
        """
        # Recuperación de los datos introducidos por el usuario.
        fecha = self.cal.get_date()
        campo = self.campo_var.get()
        modalidad = self.modalidad_var.get()
        hora = self.hora_var.get()
        nombre = self.nombre_entry.get().strip()
        telefono = self.tel_entry.get().strip()

        # Validación básica de presencia de datos obligatorios.
        ok, msg = validar_campos_reserva(campo, hora, nombre, telefono)
        if not ok:
            messagebox.showerror("Campos incompletos", msg)
            return

        # Comprobación de que exista una modalidad seleccionada.
        if not modalidad:
            messagebox.showerror("Campos incompletos", "Debes seleccionar una modalidad")
            return

        # Validación de la fecha elegida.
        ok, msg = validar_fecha(fecha)
        if not ok:
            messagebox.showerror("Fecha no válida", msg)
            return

        # Validación de que la hora seleccionada no haya pasado.
        ok, msg = validar_hora_no_pasada(fecha, hora)
        if not ok:
            messagebox.showerror("Hora no válida", msg)
            return

        # Validación del formato del teléfono.
        ok, msg = validar_telefono(telefono)
        if not ok:
            messagebox.showerror("Teléfono no válido", msg)
            return

        # Comprobación de disponibilidad real en el sistema
        # antes de continuar con el pago y el guardado.
        disponible, msg_disp = comprobar_disponibilidad(fecha, campo, hora, modalidad)
        if not disponible:
            messagebox.showerror(
                "❌ No disponible",
                f"{campo} ({modalidad}) a las {hora} el {fecha} ya está reservado.\n\nPor favor elige otra hora o fecha."
            )
            return

        def _guardar_tras_pago():
            """
            Función interna que se ejecuta una vez confirmado el pago.

            Su responsabilidad es persistir la reserva en el sistema
            y actualizar la interfaz tras una operación exitosa.
            """
            ok2, msg2 = crear_reserva(fecha, campo, hora, modalidad, nombre, telefono)

            if ok2:
                messagebox.showinfo(
                    "✅ Reserva confirmada",
                    f"¡Reserva realizada con éxito!\n\n"
                    f"📅 Fecha:      {fecha}\n"
                    f"🏟️ Campo:      {campo}\n"
                    f"⚽ Modalidad: {modalidad}\n"
                    f"🕐 Hora:       {hora}\n"
                    f"👤 Nombre:    {nombre}"
                )

                # Limpieza de los campos personales tras registrar
                # correctamente la reserva.
                self.nombre_entry.delete(0, tk.END)
                self.tel_entry.delete(0, tk.END)

                # Actualización de la barra de estado para informar
                # del resultado de la operación.
                self._actualizar_estado(
                    f"✓  Reserva creada — {campo} · {modalidad} · {fecha} · {hora}",
                    "#10b981"
                )
            else:
                messagebox.showerror("Error al reservar", msg2)

        # Se abre el diálogo de pago y, tras confirmarse, se
        # ejecuta la función de guardado definida anteriormente.
        PagoDialog(
            parent=self,
            fecha=fecha,
            campo=campo,
            hora=hora,
            nombre=nombre,
            telefono=telefono,
            modalidad=modalidad,
            on_confirmar=_guardar_tras_pago
        )

    # CARGA DE RESERVAS EN ADMINISTRACIÓN
    # ──────────────────────────────────────────────────────────
    def _accion_cargar_reservas(self):
        """
        Carga las reservas desde el servicio correspondiente y las
        muestra en la tabla del panel de administración.

        Además, actualiza el contador de resultados, los KPI y la
        barra de estado.
        """
        # Limpieza previa de la tabla para evitar duplicados.
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        filtro = self.filtro_campo_var.get()
        reservas = cargar_reservas(filtro)

        if reservas is None:
            messagebox.showerror("Error", "No se pudieron cargar las reservas")
            return

        # Inserción de cada reserva en la tabla.
        for r in reservas:
            ts = r.get("timestamp", "")

            # Se intenta convertir el timestamp a un formato más
            # legible para el administrador.
            try:
                ts = datetime.fromisoformat(ts).strftime("%d/%m/%Y %H:%M")
            except Exception:
                ts = ts[:16] if ts else "—"

            self.tabla.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["fecha"],
                    r["campo"],
                    r.get("modalidad", "—"),
                    r["hora"],
                    r["nombre"],
                    r["telefono"],
                    r["estado"],
                    ts
                ),
                tags=(r["estado"],)
            )

        total = len(reservas)
        self.label_total.config(text=f"Mostrando {total} reserva{'s' if total != 1 else ''}")
        self._actualizar_kpis(reservas)
        self._actualizar_estado(f"✓  {total} reservas cargadas · {datetime.now().strftime('%H:%M')}")

    # CANCELACIÓN DE RESERVAS
    # ──────────────────────────────────────────────────────────
    def _accion_cancelar(self):
        """
        Cancela lógicamente la reserva seleccionada en la tabla.

        La cancelación no elimina el registro, sino que modifica su
        estado para conservar el historial en Firebase.
        """
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona una reserva de la tabla primero")
            return

        # Recuperación de los datos de la fila seleccionada.
        item = self.tabla.item(seleccion[0])
        doc_id = item["values"][0]
        fecha = item["values"][1]
        campo = item["values"][2]
        modalidad = item["values"][3]
        hora = item["values"][4]
        nombre = item["values"][5]

        # Confirmación previa para evitar cancelaciones accidentales.
        if not messagebox.askyesno(
            "Confirmar cancelación",
            f"¿Cancelar la reserva de {nombre} en {campo} ({modalidad})\n"
            f"a las {hora} del {fecha}?\n\n"
            f"La reserva quedará marcada como cancelada\ny quedará registro en el historial."
        ):
            return

        ok, msg = cancelar_reserva_por_id(doc_id)
        if ok:
            messagebox.showinfo("✅ Cancelada", "Reserva cancelada correctamente.\nEl historial queda guardado en Firebase.")
            self._accion_cargar_reservas()
            self._actualizar_estado(f"✓  Reserva cancelada — {campo} · {modalidad} · {fecha}", COLOR_PELIGRO)
        else:
            messagebox.showerror("Error", msg)

    # ELIMINACIÓN DEFINITIVA DE RESERVAS
    # ──────────────────────────────────────────────────────────
    def _accion_eliminar(self):
        """
        Elimina permanentemente la reserva seleccionada.

        A diferencia de la cancelación, esta operación borra el
        registro por completo, por lo que no puede deshacerse.
        """
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona una reserva de la tabla primero")
            return

        # Recuperación de la reserva seleccionada para construir
        # el mensaje de confirmación.
        item = self.tabla.item(seleccion[0])
        doc_id = item["values"][0]
        fecha = item["values"][1]
        campo = item["values"][2]
        modalidad = item["values"][3]
        hora = item["values"][4]
        nombre = item["values"][5]

        # Confirmación reforzada debido a que la operación implica pérdida permanente de información.
        if not messagebox.askyesno(
            "⚠️ Eliminar permanentemente",
            f"¿Eliminar PERMANENTEMENTE la reserva?\n\n"
            f"📅 {fecha}  |  🏟️ {campo} ({modalidad})  |  🕐 {hora}\n"
            f"👤 {nombre}\n\n"
            f"⚠️ Esta acción NO se puede deshacer.\n"
            f"Se perderá el historial de esta reserva.",
            icon="warning"
        ):
            return

        ok, msg = eliminar_reserva_por_id(doc_id)
        if ok:
            messagebox.showinfo("✅ Eliminada", "Reserva eliminada permanentemente.")
            self._accion_cargar_reservas()
            self._actualizar_estado(f"🗑️  Reserva eliminada — {campo} · {modalidad} · {fecha}", "#64748b")
        else:
            messagebox.showerror("Error", msg)