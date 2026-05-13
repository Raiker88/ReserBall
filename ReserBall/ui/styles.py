# Estilos profesionales para ReserBall
import tkinter as tk
from tkinter import ttk

# ── PALETA DE COLORES ─────────────────────────────────
COLOR_PRIMARIO      = "#1e3a8a"   # Azul profundo
COLOR_SECUNDARIO    = "#3b82f6"   # Azul medio
COLOR_EXITO         = "#10b981"   # Verde
COLOR_PELIGRO       = "#ef4444"   # Rojo
COLOR_INFO          = "#06b6d4"   # Cyan
COLOR_ADVERTENCIA   = "#f59e0b"   # Naranja
COLOR_FONDO         = "#f1f5f9"   # Gris claro fondo general
COLOR_CARD          = "#ffffff"   # Blanco tarjetas
COLOR_BLANCO        = "#ffffff"
COLOR_TEXTO         = "#1e293b"   # Gris oscuro
COLOR_TEXTO_CLARO   = "#64748b"   # Gris medio
COLOR_BORDER        = "#e2e8f0"   # Gris borde

COLORES_ESTADO = {
    "pendiente":  "#dcfce7",
    "cancelada":  "#fee2e2",
    "completada": "#dbeafe",
}

COLORES_TEXTO_ESTADO = {
    "pendiente":  "#16a34a",
    "cancelada":  "#dc2626",
    "completada": "#2563eb",
}


def aplicar_estilos(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg=COLOR_FONDO)

    # ── NOTEBOOK ──────────────────────────────────────
    style.configure(
        "TNotebook",
        background=COLOR_PRIMARIO,
        borderwidth=0,
        tabmargins=[0, 0, 0, 0]
    )
    style.configure(
        "TNotebook.Tab",
        padding=[20, 10],
        font=("Segoe UI", 10, "bold"),
        background="#172554",
        foreground="#94a3b8"
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLOR_FONDO)],
        foreground=[("selected", COLOR_PRIMARIO)],
        expand=[("selected", [0, 0, 0, 0])]
    )

    # ── FRAMES ────────────────────────────────────────
    style.configure("TFrame", background=COLOR_FONDO)
    style.configure("Card.TFrame", background=COLOR_CARD, relief="flat")
    style.configure(
        "TLabelframe",
        background=COLOR_CARD,
        bordercolor=COLOR_BORDER,
        relief="solid",
        borderwidth=1
    )
    style.configure(
        "TLabelframe.Label",
        font=("Segoe UI", 10, "bold"),
        background=COLOR_CARD,
        foreground=COLOR_PRIMARIO,
        padding=[4, 0]
    )

    # ── ETIQUETAS ─────────────────────────────────────
    style.configure(
        "TLabel",
        background=COLOR_FONDO,
        font=("Segoe UI", 10),
        foreground=COLOR_TEXTO
    )
    style.configure(
        "Titulo.TLabel",
        font=("Segoe UI", 16, "bold"),
        foreground=COLOR_PRIMARIO,
        background=COLOR_FONDO
    )
    style.configure(
        "Subtitulo.TLabel",
        font=("Segoe UI", 10),
        foreground=COLOR_TEXTO_CLARO,
        background=COLOR_FONDO
    )
    style.configure(
        "Card.TLabel",
        background=COLOR_CARD,
        font=("Segoe UI", 10),
        foreground=COLOR_TEXTO
    )
    style.configure(
        "KPI.TLabel",
        background=COLOR_CARD,
        font=("Segoe UI", 26, "bold"),
        foreground=COLOR_PRIMARIO
    )
    style.configure(
        "KPITitulo.TLabel",
        background=COLOR_CARD,
        font=("Segoe UI", 9),
        foreground=COLOR_TEXTO_CLARO
    )
    style.configure(
        "StatusBar.TLabel",
        background=COLOR_PRIMARIO,
        font=("Segoe UI", 9),
        foreground="#94a3b8",
        padding=[10, 5]
    )

    # ── BOTONES ───────────────────────────────────────
    style.configure(
        "Primario.TButton",
        font=("Segoe UI", 11, "bold"),
        foreground=COLOR_BLANCO,
        background=COLOR_EXITO,
        borderwidth=0,
        padding=[20, 12]
    )
    style.map("Primario.TButton",
              background=[("active", "#059669")])

    style.configure(
        "Peligro.TButton",
        font=("Segoe UI", 10, "bold"),
        foreground=COLOR_BLANCO,
        background=COLOR_PELIGRO,
        borderwidth=0,
        padding=[14, 10]
    )
    style.map("Peligro.TButton",
              background=[("active", "#dc2626")])

    style.configure(
        "Secundario.TButton",
        font=("Segoe UI", 10),
        foreground=COLOR_BLANCO,
        background="#475569",
        borderwidth=0,
        padding=[14, 10]
    )
    style.map("Secundario.TButton",
              background=[("active", "#334155")])

    style.configure(
        "Info.TButton",
        font=("Segoe UI", 10, "bold"),
        foreground=COLOR_BLANCO,
        background=COLOR_SECUNDARIO,
        borderwidth=0,
        padding=[14, 10]
    )
    style.map("Info.TButton",
              background=[("active", "#2563eb")])

    # ── ENTRADAS ──────────────────────────────────────
    style.configure(
        "TEntry",
        font=("Segoe UI", 10),
        padding=[10, 8],
        relief="solid",
        bordercolor=COLOR_BORDER,
        fieldbackground=COLOR_BLANCO
    )
    style.map("TEntry",
              bordercolor=[("focus", COLOR_SECUNDARIO)])

    style.configure(
        "TCombobox",
        font=("Segoe UI", 10),
        padding=[8, 7],
        fieldbackground=COLOR_BLANCO
    )

    # ── TREEVIEW ──────────────────────────────────────
    style.configure(
        "Treeview",
        font=("Segoe UI", 10),
        rowheight=36,
        background=COLOR_CARD,
        fieldbackground=COLOR_CARD,
        foreground=COLOR_TEXTO,
        borderwidth=0,
        relief="flat"
    )
    style.configure(
        "Treeview.Heading",
        font=("Segoe UI", 10, "bold"),
        background=COLOR_PRIMARIO,
        foreground=COLOR_BLANCO,
        padding=[10, 8],
        relief="flat"
    )
    style.map(
        "Treeview",
        background=[("selected", "#bfdbfe")],
        foreground=[("selected", COLOR_PRIMARIO)]
    )
    style.map("Treeview.Heading",
              background=[("active", "#172554")])

    # ── SCROLLBAR ─────────────────────────────────────
    style.configure(
        "Vertical.TScrollbar",
        background=COLOR_BORDER,
        troughcolor=COLOR_FONDO,
        borderwidth=0,
        arrowsize=12,
        width=10
    )

    # ── SEPARADOR ─────────────────────────────────────
    style.configure(
        "TSeparator",
        background=COLOR_BORDER
    )