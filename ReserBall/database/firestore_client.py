# Conectamos la Firebase usando las credenciales
import firebase_admin
from firebase_admin import credentials, firestore
from pathlib import Path

db = None
firebase_ok = False

def inicializar_firebase():
    global db, firebase_ok

    try:
        # Si ya hay una app iniciada, reutilizamos el cliente directamente
        if firebase_admin._apps:
            db = firestore.client()
            firebase_ok = True
            print("✅ Firestore ya estaba conectado, reutilizando instancia")
            return firebase_ok

        ruta_base = Path(__file__).resolve().parent.parent
        ruta_credenciales = ruta_base / "firebase_credentials.json"

        cred = credentials.Certificate(str(ruta_credenciales))
        firebase_admin.initialize_app(cred)

        db = firestore.client()
        firebase_ok = True
        print("✅ Firestore conectado correctamente")

    except Exception as e:
        firebase_ok = False
        print(f"❌ Error al conectar con Firebase: {e}")

    return firebase_ok


def get_db():
    return db