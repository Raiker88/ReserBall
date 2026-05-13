# Gestión de la ventana emergente del login

import tkinter as tk
from tkinter import ttk, messagebox
from config.settings import ADMIN_PASSWORD
from ui.styles import COLOR_PRIMARIO, COLOR_FONDO, COLOR_BLANCO

def mostrar_login_admin(root, notebook, on_exito):
    """
    Muestra una ventana modal que pide la contraseña de administrador.

    Parámetros:
    - root: la ventana principal de la app (necesaria para centrar el diálogo)
    - notebook: el widget de pestañas (para volver a la pestaña 0 si falla)
    - on_exito: función a llamar si la contraseña es correcta (callback)
    """

    # Creamos la ventana emergente
    ventana = tk.Toplevel(root)
    ventana.title("Acceso Administrador")
    ventana.geometry("380x220")
    ventana.resizable(False, False)
    ventana.configure(bg=COLOR_FONDO)

    # grab_set() bloquea la ventana principal mientras este diálogo está abierto
    # Así el usuario no puede interactuar con la app sin cerrar primero este popup
    ventana.grab_set()

    # Centramos la ventana respecto a la ventana principal
    ventana.update_idletasks()
    x = root.winfo_x() + (root.winfo_width() // 2) - 190
    y = root.winfo_y() + (root.winfo_height() // 2) - 110
    ventana.geometry(f"+{x}+{y}")

    # ── CONTENIDO DEL DIÁLOGO ─────────────────────────────

    # Marco interior con padding para dar espacio visual
    frame = tk.Frame(ventana, bg=COLOR_FONDO, padx=30, pady=20)
    frame.pack(fill="both", expand=True)

    # Icono y título del diálogo
    tk.Label(
        frame,
        text="🔒  Área de Administración",
        font=("Segoe UI", 13, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_PRIMARIO
    ).pack(pady=(0, 5))

    tk.Label(
        frame,
        text="Introduce la contraseña para continuar",
        font=("Segoe UI", 9),
        bg=COLOR_FONDO,
        fg="#7f8c8d"
    ).pack(pady=(0, 15))

    # Campo de contraseña (show="*" oculta los caracteres)
    pass_var = tk.StringVar()
    entry = ttk.Entry(frame, textvariable=pass_var, show="*", width=30, font=("Segoe UI", 11))
    entry.pack(pady=(0, 15), ipady=4)
    entry.focus()  # El cursor aparece directamente en este campo al abrir

    # ── FUNCIÓN DE VERIFICACIÓN ───────────────────────────
    def verificar():
        """
        Compara la contraseña introducida con la almacenada en settings.
        Si es correcta, cierra el diálogo y ejecuta el callback on_exito.
        Si es incorrecta, muestra un error y vuelve a la pestaña principal.
        """
        if pass_var.get() == ADMIN_PASSWORD:
            ventana.destroy()
            on_exito()  # Llamamos al callback que cargará las reservas
        else:
            messagebox.showerror("Acceso denegado", "Contraseña incorrecta", parent=ventana)
            notebook.select(0)  # Volvemos a la pestaña Reservar
            ventana.destroy()

    # Botón de confirmación
    ttk.Button(
        frame,
        text="Entrar",
        style="Secundario.TButton",
        command=verificar
    ).pack()

    # Función que se ejecuta si el usuario cierra la ventana con la X
    # Sin esto, podría saltarse el login cerrando el diálogo
    def al_cerrar():
        notebook.select(0)
        ventana.destroy()

    # Asignamos al_cerrar al evento de cierre de la ventana
    ventana.protocol("WM_DELETE_WINDOW", al_cerrar)

    # Permitimos confirmar la contraseña pulsando Enter además del botón
    ventana.bind("<Return>", lambda e: verificar())