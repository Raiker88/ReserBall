# Descripción:
# Punto de entrada principal de la aplicación ReserBall.
#
# Este archivo es el único que debe ejecutarse directamente
# para arrancar la aplicación. Su responsabilidad se limita
# a instanciar la ventana de inicio y ceder el control al
# bucle principal de eventos de Tkinter.
#
# Al mantener este archivo lo más reducido posible, se separa
# claramente la inicialización del programa de la lógica de
# negocio y de la interfaz gráfica, que residen en sus
# respectivos módulos.


import sys
import os

# Importación de la ventana raíz de la aplicación.
# HomeApp hereda de tk.Tk y gestiona la pantalla de inicio,
# la conexión con Firebase y la navegación hacia el resto
# de vistas de la aplicación.
from ui.home import HomeApp


def resource_path(relative_path):
    """
    Resuelve la ruta absoluta a un recurso estático.

    Esta función es necesaria para que la aplicación localice
    correctamente sus recursos (imágenes, iconos, etc.) tanto
    al ejecutarse como script Python en desarrollo como cuando
    se empaqueta en un ejecutable con PyInstaller.
    """
    if hasattr(sys, '_MEIPASS'):
        # Entorno de producción: ruta dentro de la carpeta
        # temporal creada por el bootloader de PyInstaller.
        return os.path.join(sys._MEIPASS, relative_path)

    # Entorno de desarrollo: ruta relativa al directorio
    # de trabajo desde donde se lanza el script.
    return os.path.join(os.path.abspath("."), relative_path)


# Punto de entrada del programa.
# La comprobación __name__ == "__main__" garantiza que este
# bloque solo se ejecute cuando el archivo se lanza
# directamente, y no si fuera importado por otro módulo.

if __name__ == "__main__":
    # Instanciación de la ventana raíz. El constructor de
    # HomeApp inicializa Firebase, configura la ventana y construye la interfaz gráfica de bienvenida.
    app = HomeApp()

    # Inicio del bucle principal de eventos de Tkinter.
    # mainloop() mantiene la aplicación activa y en escucha
    # de eventos del usuario (clics, teclado, etc.) hasta que se cierra la ventana principal.
    app.mainloop()