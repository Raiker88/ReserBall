# services/reserva_service.py
from datetime import datetime
from database.firestore_client import get_db

# Generar las reservas
def generar_id_reserva(fecha, campo, hora, modalidad):
    """ID único por reserva — incluye timestamp para permitir historial."""
    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{fecha}_{campo}_{modalidad}_{hora}_{ts}".replace(" ", "_")

#Comprende los campos de disponibilidad
def comprobar_disponibilidad(fecha, campo, hora, modalidad):
    """Busca por campo/fecha/hora/modalidad — no por doc_id."""
    db = get_db()
    if db is None:
        return False, "Firebase no está conectado"
    try:
        docs = (
            db.collection("reservas")
            .where("fecha",     "==", fecha)
            .where("campo",     "==", campo)
            .where("hora",      "==", hora)
            .where("modalidad", "==", modalidad)
            .stream()
        )
        for doc in docs:
            estado = doc.to_dict().get("estado", "pendiente")
            if estado in ("pendiente", "completada"):
                return False, f"{campo} ({modalidad}) a las {hora} ya está reservado"
        return True, ""
    except Exception as e:
        return False, str(e)

# Crear reserva e introduce la información en la firebase 
def crear_reserva(fecha, campo, hora, modalidad, nombre, telefono):
    db = get_db()
    if db is None:
        return False, "Firebase no está conectado"
    try:
        # Comprobar disponibilidad antes de crear
        disponible, msg = comprobar_disponibilidad(fecha, campo, hora, modalidad)
        if not disponible:
            return False, msg

        doc_id  = generar_id_reserva(fecha, campo, hora, modalidad)
        doc_ref = db.collection("reservas").document(doc_id)
        doc_ref.set({
            "nombre":    nombre,
            "telefono":  telefono,
            "campo":     campo,
            "modalidad": modalidad,
            "fecha":     fecha,
            "hora":      hora,
            "estado":    "pendiente",
            "timestamp": datetime.now().isoformat()
        })
        return True, ""
    except Exception as e:
        return False, str(e)

#Carga las reservas del modo administrador
def cargar_reservas(filtro_campo="Todos"):
    db = get_db()
    if db is None:
        return None
    try:
        query = db.collection("reservas")
        if filtro_campo != "Todos":
            query = query.where("campo", "==", filtro_campo)
        docs     = query.stream()
        reservas = []
        for doc in docs:
            d      = doc.to_dict()
            estado = d.get("estado", "pendiente")
            if estado == "pendiente":
                try:
                    fecha_hora_str = f"{d.get('fecha')} {d.get('hora')}"
                    fecha_hora_dt  = datetime.strptime(fecha_hora_str, "%Y-%m-%d %H:%M")
                    if fecha_hora_dt < datetime.now():
                        estado = "completada"
                        db.collection("reservas").document(doc.id).update({"estado": "completada"})
                except:
                    pass
            reservas.append({
                "id":        doc.id,
                "fecha":     d.get("fecha"),
                "campo":     d.get("campo"),
                "modalidad": d.get("modalidad", "—"),
                "hora":      d.get("hora"),
                "nombre":    d.get("nombre"),
                "telefono":  d.get("telefono"),
                "estado":    estado,
                "timestamp": d.get("timestamp", "")
            })
        # Ordenar por fecha y hora
        reservas.sort(key=lambda r: (r["fecha"] or "", r["hora"] or ""))
        return reservas
    except Exception as e:
        print(f"Error al cargar reservas: {e}")
        return None

# Cancela las reservas
def cancelar_reserva_por_id(doc_id):
    db = get_db()
    if db is None:
        return False, "Firebase no está conectado"
    try:
        db.collection("reservas").document(doc_id).update({
            "estado":             "cancelada",
            "timestamp_cancelado": datetime.now().isoformat()
        })
        return True, ""
    except Exception as e:
        return False, str(e)


def eliminar_reserva_por_id(doc_id):
    db = get_db()
    if db is None:
        return False, "Firebase no está conectado"
    try:
        db.collection("reservas").document(doc_id).delete()
        return True, ""
    except Exception as e:
        return False, str(e)


# ── Compatibilidad hacia atrás (por si se usan en otros sitios) ──
def cancelar_reserva(fecha, campo, hora, modalidad):
    db = get_db()
    if db is None:
        return False, "Firebase no está conectado"
    try:
        docs = (
            db.collection("reservas")
            .where("fecha",     "==", fecha)
            .where("campo",     "==", campo)
            .where("hora",      "==", hora)
            .where("modalidad", "==", modalidad)
            .stream()
        )
        for doc in docs:
            if doc.to_dict().get("estado") in ("pendiente", "completada"):
                doc.reference.update({
                    "estado":              "cancelada",
                    "timestamp_cancelado": datetime.now().isoformat()
                })
                return True, ""
        return False, "No se encontró la reserva"
    except Exception as e:
        return False, str(e)


def eliminar_reserva(fecha, campo, hora, modalidad):
    db = get_db()
    if db is None:
        return False, "Firebase no está conectado"
    try:
        docs = (
            db.collection("reservas")
            .where("fecha",     "==", fecha)
            .where("campo",     "==", campo)
            .where("hora",      "==", hora)
            .where("modalidad", "==", modalidad)
            .stream()
        )
        for doc in docs:
            doc.reference.delete()
        return True, ""
    except Exception as e:
        return False, str(e)