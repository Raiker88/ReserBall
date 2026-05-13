# Guardamos constantes como contraseñas, campos u otros datos

# Título
APP_TITLE = "ReserBall - Reserva de Campos de Fútbol"

# Contraseña de administración
ADMIN_PASSWORD = "Iker8822"

# Lista de campos disponibles para reservar
CAMPOS = [
    "Centro deportivo Antonio Álvarez (Tejares)",
    "Centro Deportivo Vega de Triana",
    "Centro deportivo Fútbol San Pablo",
    "Centro deportivo Bermejales I",
    "Centro deportivo Calavera"
]

# Horarios disponibles para la reserva
HORAS = ["10:00", "11:30", "13:00", "16:00", "17:30",
         "19:00", "20:30", "21:00"]

# Colores de los estados de reserva
COLORES_ESTADO = {
    "pendiente":      "#d4edda",  # Verde claro
    "cancelada":      "#f8d7da",  # Rojo claro
    "completada":     "#cce5ff",  # Azul claro
    "pendiente_pago": "#fff3cd"   # Naranja claro (nuevo estado para pago)
}