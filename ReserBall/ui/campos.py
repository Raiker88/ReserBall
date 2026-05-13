# Descripción:
# Este módulo construye la pestaña de visualización de campos
# deportivos disponibles en Sevilla. Muestra una lista de
# tarjetas con información de cada campo y, si la librería
# tkintermapview está disponible, integra un mapa interactivo
# con la ubicación de cada instalación.
#
# El módulo expone una función pública principal:
#   - construir_tab_campos: llamada desde la ventana principal
#     para inicializar el contenido de esta pestaña.

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

# Importación opcional del mapa interactivo.
# Si la librería no está instalada, se muestra un mensaje de
# sustitución sin interrumpir la ejecución de la aplicación.
try:
    import tkintermapview
    MAPA_DISPONIBLE = True
except ImportError:
    MAPA_DISPONIBLE = False

# Importación de la paleta de colores compartida por toda la UI.
from ui.styles import (
    COLOR_PRIMARIO, COLOR_FONDO, COLOR_CARD, COLOR_BLANCO,
    COLOR_TEXTO, COLOR_TEXTO_CLARO, COLOR_BORDER, COLOR_SECUNDARIO
)

# Rutas base del módulo y del directorio de recursos gráficos.
# Se calculan de forma relativa al archivo actual para garantizar
# compatibilidad con distintos entornos de ejecución.

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Catálogo de campos deportivos disponibles en la aplicación.
# Cada entrada contiene los datos necesarios para construir la
# tarjeta visual del campo y para posicionarlo en el mapa.

DATOS_CAMPOS = [
    {
        "nombre":      "Centro deportivo Antonio Álvarez (Tejares)",
        "direccion":   "Ronda Triana 5 · 41010 Sevilla",
        "modalidades": ["Fútbol 5"],
        "precio":      "20€/hora",
        "imagen":      "Campo1.png",
        "campo_id":    "Centro deportivo Antonio Álvarez (Tejares)",
        "lat": 37.3882, "lon": -6.0089
    },
    {
        "nombre":      "Centro Deportivo Vega de Triana",
        "direccion":   "Ctra. Muro de Defensa s/n · 41010 Sevilla",
        "modalidades": ["Fútbol 5", "Fútbol 7", "Fútbol 11"],
        "precio":      "20-25-30€/hora",
        "imagen":      "Campo2.png",
        "campo_id":    "Centro Deportivo Vega de Triana",
        "lat": 37.3795, "lon": -6.0120
    },
    {
        "nombre":      "Centro deportivo Fútbol San Pablo",
        "direccion":   "C/ Tesalónica s/n · 41007 Sevilla",
        "modalidades": ["Fútbol 5", "Fútbol 7", "Fútbol 11"],
        "precio":      "20-25-30€/hora",
        "imagen":      "Campo3.png",
        "campo_id":    "Centro deportivo Fútbol San Pablo",
        "lat": 37.4050, "lon": -5.9630
    },
    {
        "nombre":      "Centro deportivo Bermejales I",
        "direccion":   "Avda. Virgen de la Esperanza · Sevilla",
        "modalidades": ["Fútbol 5"],
        "precio":      "20€/hora",
        "imagen":      "Campo4.png",
        "campo_id":    "Centro deportivo Bermejales I",
        "lat": 37.3650, "lon": -5.9900
    },
    {
        "nombre":      "Centro deportivo Calavera",
        "direccion":   "C/ Hespérides s/n · 41008 Sevilla",
        "modalidades": ["Fútbol 5", "Fútbol 7", "Fútbol 11"],
        "precio":      "20-25-30€/hora",
        "imagen":      "Campo5.png",
        "campo_id":    "Centro deportivo Calavera",
        "lat": 37.3920, "lon": -5.9650
    },
]

# Colores asignados a cada modalidad de juego para los badges identificativos mostrados en las tarjetas.
# Cada valor es una tupla (color_fondo, color_texto).

COLOR_MODALIDAD = {
    "Fútbol 5":  ("#dcfce7", "#166534"),
    "Fútbol 7":  ("#dbeafe", "#1e40af"),
    "Fútbol 11": ("#fef9c3", "#854d0e"),
}


def construir_tab_campos(parent, on_reservar):
    """
    Construye el contenido completo de la pestaña de campos.

    Esta función se encarga de:
    - Renderizar la cabecera informativa.
    - Crear una lista desplazable con una tarjeta por campo.
    - Mostrar el mapa interactivo si tkintermapview está disponible,
      o un mensaje alternativo en caso contrario.

    Parámetros:
        parent: contenedor padre proporcionado por el Notebook.
        on_reservar (callable): función de callback que recibe el
            identificador de campo y redirige al formulario de
            reserva.
    """
    # Se almacenan referencias a las imágenes en el contenedor padre
    # para evitar que el recolector de basura las elimine prematuramente,
    # lo que provocaría que no se muestren en la interfaz.
    parent._imagenes = []

    # CABECERA
    # ──────────────────────────────────────────────────────
    header = tk.Frame(parent, bg=COLOR_FONDO)
    header.pack(fill="x", padx=30, pady=(20, 5))

    tk.Label(
        header,
        text="🏟️  Campos disponibles en Sevilla",
        font=("Segoe UI", 16, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_PRIMARIO
    ).pack(side="left")

    tk.Label(
        header,
        text="Selecciona un campo para reservar directamente",
        font=("Segoe UI", 9),
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO_CLARO
    ).pack(side="right")

    tk.Frame(parent, bg="#e2e8f0", height=1).pack(fill="x", padx=30, pady=(5, 15))

    # CUERPO PRINCIPAL: lista de campos + mapa
    # ──────────────────────────────────────────────────────
    frame_cuerpo = tk.Frame(parent, bg=COLOR_FONDO)
    frame_cuerpo.pack(fill="both", expand=True, padx=30, pady=(0, 20))

    # El orden de empaquetado es importante para que el layout quede correctamente distribuido:
    #   1. Scrollbar: anclado al borde derecho.
    #   2. Mapa: columna derecha, entre la lista y el scrollbar.
    #   3. Lista: ocupa el espacio restante a la izquierda.

    # Scrollbar vertical de la lista de campos.
    scrollbar = ttk.Scrollbar(frame_cuerpo, orient="vertical")
    scrollbar.pack(side="right", fill="y")

    # Columna derecha reservada para el mapa interactivo.
    col_der = tk.Frame(frame_cuerpo, bg=COLOR_FONDO, width=380)
    col_der.pack(side="right", fill="both", padx=(12, 8))
    col_der.pack_propagate(False)

    # Columna izquierda con el listado desplazable de campos.
    col_izq = tk.Frame(frame_cuerpo, bg=COLOR_FONDO)
    col_izq.pack(side="left", fill="both", expand=True)

    # Canvas como base del área desplazable.
    # Se vincula al scrollbar para habilitar el scroll vertical.
    canvas = tk.Canvas(
        col_izq,
        bg=COLOR_FONDO,
        highlightthickness=0,
        yscrollcommand=scrollbar.set
    )
    canvas.pack(fill="both", expand=True)
    scrollbar.config(command=canvas.yview)

    # Frame interno donde se insertan las tarjetas de los campos.
    # Al redimensionarse, actualiza la región desplazable del canvas.
    frame_tarjetas = tk.Frame(canvas, bg=COLOR_FONDO)
    frame_tarjetas.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=frame_tarjetas, anchor="nw")

    # Vinculación del scroll del ratón al canvas para facilitar la navegación por la lista sin necesidad de usar la scrollbar.
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(
        int(-1 * (e.delta / 120)), "units"
    ))

    # Generación de una tarjeta visual por cada campo disponible.
    for campo in DATOS_CAMPOS:
        _crear_tarjeta(frame_tarjetas, campo, on_reservar, parent._imagenes)

    # MAPA INTERACTIVO (o mensaje alternativo)
    # ──────────────────────────────────────────────────────
    if MAPA_DISPONIBLE:
        tk.Label(
            col_der,
            text="📍  Ubicación de los campos",
            font=("Segoe UI", 10, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO
        ).pack(anchor="w", pady=(0, 8))

        borde_mapa = tk.Frame(col_der, bg=COLOR_BORDER)
        borde_mapa.pack(fill="both", expand=True)

        # Mapa centrado en Sevilla con zoom adecuado para mostrar todos los campos disponibles.
        mapa = tkintermapview.TkinterMapView(borde_mapa, corner_radius=0)
        mapa.pack(fill="both", expand=True, padx=1, pady=1)

        mapa.set_position(37.3886, -5.9823)
        mapa.set_zoom(13)

        # Inserción de un marcador por cada campo en su posición GPS.
        # Se usa solo el nombre corto del campo para no sobrecargar visualmente el mapa.
        for campo in DATOS_CAMPOS:
            mapa.set_marker(
                campo["lat"],
                campo["lon"],
                text=campo["nombre"].split("(")[0].strip()
            )
    else:
        # Si tkintermapview no está instalado, se muestra una tarjeta informativa indicando cómo habilitarlo.
        borde = tk.Frame(col_der, bg=COLOR_BORDER)
        borde.pack(fill="both", expand=True)

        card = tk.Frame(borde, bg=COLOR_CARD)
        card.pack(fill="both", expand=True, padx=1, pady=1)

        tk.Label(
            card,
            text="🗺️",
            font=("Segoe UI", 48),
            bg=COLOR_CARD,
            fg="#94a3b8"
        ).pack(expand=True)

        tk.Label(
            card,
            text="Instala tkintermapview\npara ver el mapa",
            font=("Segoe UI", 10),
            bg=COLOR_CARD,
            fg=COLOR_TEXTO_CLARO,
            justify="center"
        ).pack(pady=(0, 40))


def _crear_tarjeta(parent, campo, on_reservar, imagenes_ref):
    """
    Crea la tarjeta visual de un campo deportivo.

    Cada tarjeta incluye tres secciones horizontales:
    - Imagen del campo a la izquierda.
    - Información central: nombre, dirección y modalidades.
    - Panel derecho: precio y botón de reserva.

    Parámetros:
        parent: contenedor padre donde se añade la tarjeta.
        campo (dict): datos del campo a representar.
        on_reservar (callable): función de callback para iniciar
            el proceso de reserva al pulsar el botón.
        imagenes_ref (list): lista donde se almacenan referencias a
            las imágenes cargadas para evitar que sean eliminadas
            por el recolector de basura de Python.
    """
    borde = tk.Frame(parent, bg="#e2e8f0")
    borde.pack(fill="x", pady=(0, 12))

    card = tk.Frame(borde, bg=COLOR_CARD)
    card.pack(fill="x", padx=1, pady=1)

    # SECCIÓN IMAGEN
    # ──────────────────────────────────────────────────────
    frame_img = tk.Frame(card, bg="#e2e8f0", width=220, height=148)
    frame_img.pack(side="left")
    frame_img.pack_propagate(False)

    ruta_img = os.path.join(ASSETS_DIR, campo["imagen"])

    try:
        img  = Image.open(ruta_img).resize((220, 148), Image.LANCZOS)
        foto = ImageTk.PhotoImage(img)

        # La referencia a la imagen se guarda en la lista externa para que no sea destruida por el recolector de basura.
        imagenes_ref.append(foto)
        tk.Label(frame_img, image=foto, bg="#e2e8f0").pack(fill="both", expand=True)

    except Exception as ex:
        # Si la imagen no puede cargarse, se muestra un icono sustitutivo sin interrumpir la interfaz.
        print(f"[campos.py] ERROR cargando {ruta_img}: {ex}")
        tk.Label(
            frame_img,
            text="🏟️",
            font=("Segoe UI", 36),
            bg="#e2e8f0",
            fg="#94a3b8"
        ).pack(expand=True)

    # SECCIÓN INFORMACIÓN
    # ──────────────────────────────────────────────────────
    frame_info = tk.Frame(card, bg=COLOR_CARD, padx=20, pady=14)
    frame_info.pack(side="left", fill="both", expand=True)

    # Nombre del campo.
    tk.Label(
        frame_info,
        text=campo["nombre"],
        font=("Segoe UI", 12, "bold"),
        bg=COLOR_CARD,
        fg=COLOR_TEXTO,
        anchor="w"
    ).pack(fill="x")

    # Dirección del campo.
    tk.Label(
        frame_info,
        text=f"📍 {campo['direccion']}",
        font=("Segoe UI", 9),
        bg=COLOR_CARD,
        fg=COLOR_TEXTO_CLARO,
        anchor="w"
    ).pack(fill="x", pady=(4, 10))

    # Badges de modalidades disponibles.
    # Cada badge usa el esquema de colores definido en COLOR_MODALIDAD.
    frame_badges = tk.Frame(frame_info, bg=COLOR_CARD)
    frame_badges.pack(anchor="w")

    for modalidad in campo["modalidades"]:
        bg_c, fg_c = COLOR_MODALIDAD.get(modalidad, ("#f1f5f9", "#475569"))
        tk.Label(
            frame_badges,
            text=modalidad,
            font=("Segoe UI", 8, "bold"),
            bg=bg_c,
            fg=fg_c,
            padx=8,
            pady=3
        ).pack(side="left", padx=(0, 6))

    # SECCIÓN PRECIO Y BOTÓN DE RESERVA
    # ──────────────────────────────────────────────────────
    frame_der = tk.Frame(card, bg=COLOR_CARD, padx=20, pady=14)
    frame_der.pack(side="right", fill="y")

    # Precio de la sesión.
    tk.Label(
        frame_der,
        text=campo["precio"],
        font=("Segoe UI", 14, "bold"),
        bg=COLOR_CARD,
        fg=COLOR_PRIMARIO
    ).pack(anchor="e", pady=(10, 4))

    tk.Label(
        frame_der,
        text="por sesión de 1h",
        font=("Segoe UI", 8),
        bg=COLOR_CARD,
        fg=COLOR_TEXTO_CLARO
    ).pack(anchor="e", pady=(0, 16))

    # Botón de reserva. Se captura el identificador del campo mediante el parámetro por defecto del lambda para evitar
    # la captura tardía de la variable de bucle.
    campo_id = campo["campo_id"]
    btn = tk.Button(
        frame_der,
        text="Reservar este campo →",
        font=("Segoe UI", 10, "bold"),
        bg=COLOR_PRIMARIO,
        fg=COLOR_BLANCO,
        activebackground="#1e40af",
        activeforeground=COLOR_BLANCO,
        relief="flat",
        padx=16,
        pady=8,
        cursor="hand2",
        command=lambda c=campo_id: on_reservar(c)
    )
    btn.pack(anchor="e")

    # Efecto hover sobre el botón de reserva.
    btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#1e3a8a"))
    btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLOR_PRIMARIO))