# Descripción:
# Módulo de utilidad para la resolución de rutas a recursos
# estáticos de la aplicación (imágenes, iconos, archivos de
# configuración, etc.).
#
# Su función principal garantiza que las rutas funcionen
# correctamente tanto en entorno de desarrollo como cuando
# la aplicación se empaqueta como ejecutable con PyInstaller.

import os
import sys


def resource_path(relative_path):
    """
    Resuelve la ruta absoluta a un recurso estático de la aplicación.

    Cuando PyInstaller empaqueta la aplicación con la opción
    --onefile, extrae todos los recursos a una carpeta temporal
    en tiempo de ejecución y almacena su ruta en el atributo
    sys._MEIPASS. Esta función detecta si el programa está
    corriendo como ejecutable empaquetado o como script Python
    normal, y devuelve la ruta correcta en cada caso.

    Comportamiento:
        - En producción (ejecutable .exe): devuelve la ruta dentro
          de la carpeta temporal generada por PyInstaller.
        - En desarrollo (script .py): devuelve la ruta relativa al
          directorio de trabajo actual.

    Parámetros:
        relative_path (str): ruta relativa al recurso, por ejemplo
            "logo_reserball.png" o "assets/Campo1.png".

    Retorno:
        str: ruta absoluta al recurso, válida en ambos entornos.

    Ejemplo de uso:
        ruta = resource_path("logo_reserball.ico")
        self.iconbitmap(ruta)
    """
    # Si el atributo _MEIPASS existe, la aplicación se está
    # ejecutando como un ejecutable empaquetado por PyInstaller.
    # Los recursos se encuentran en la carpeta temporal que el
    # bootloader crea al descomprimir el .exe en tiempo de ejecución.
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)

    # En desarrollo, los recursos se buscan desde el directorio
    # de trabajo actual donde se lanza el script.
    return os.path.join(os.path.abspath("."), relative_path)