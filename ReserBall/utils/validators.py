# Descripción:
# Módulo de utilidad con las funciones de validación empleadas en el formulario de reserva de ReserBall.
#
# Todas las funciones siguen la misma convención de retorno:
# una tupla (bool, str) donde el booleano indica si la
# validación fue exitosa y el string contiene el mensaje de
# error en caso contrario, o una cadena vacía si todo es correcto.
#
# Esta separación de la lógica de validación fuera de la capa
# de interfaz facilita su reutilización y su prueba de forma
# independiente.
# ============================================================

from datetime import datetime, date


def validar_campos_reserva(campo, hora, nombre, telefono):
    """
    Comprueba que todos los campos obligatorios del formulario
    de reserva estén rellenos antes de continuar el proceso.

    Parámetros:
        campo (str): nombre del campo deportivo seleccionado.
        hora (str): franja horaria seleccionada.
        nombre (str): nombre del usuario.
        telefono (str): teléfono de contacto del usuario.

    Retorno:
        tuple[bool, str]: (True, "") si todos los campos son
        válidos, o (False, mensaje_error) en caso contrario.
    """
    if not campo:
        return False, "Debes seleccionar un campo"
    if not hora:
        return False, "Debes seleccionar una hora"
    if not nombre:
        return False, "Debes introducir tu nombre"
    if not telefono:
        return False, "Debes introducir tu teléfono"

    return True, ""


def validar_fecha(fecha_str):
    """
    Comprueba que la fecha seleccionada no sea anterior a la
    fecha actual del sistema.

    La fecha se recibe en formato 'yyyy-mm-dd', que es el
    formato devuelto por el widget Calendar de tkcalendar.
    Si el formato no es correcto, se devuelve un error de
    formato en lugar de lanzar una excepción.

    Parámetros:
        fecha_str (str): fecha en formato 'yyyy-mm-dd'.

    Retorno:
        tuple[bool, str]: (True, "") si la fecha es válida y
        futura, o (False, mensaje_error) en caso contrario.
    """
    try:
        # Conversión del string al tipo date para comparar
        # directamente con la fecha actual del sistema.
        fecha_dt = datetime.strptime(fecha_str, "%Y-%m-%d").date()

        if fecha_dt < date.today():
            return False, "No puedes reservar en una fecha pasada"

        return True, ""

    except ValueError:
        # El string recibido no tiene el formato esperado.
        return False, "Formato de fecha incorrecto"


def validar_hora_no_pasada(fecha_str, hora_str):
    """
    Comprueba que la combinación de fecha y hora seleccionada
    no corresponda a un momento ya transcurrido.

    Esta validación complementa a validar_fecha: mientras que
    aquella detecta fechas pasadas a nivel de día, esta función
    detecta reservas en el mismo día actual pero en horas ya
    superadas.

    Parámetros:
        fecha_str (str): fecha en formato 'yyyy-mm-dd'.
        hora_str (str): hora en formato 'HH:MM'.

    Retorno:
        tuple[bool, str]: (True, "") si la fecha y hora son
        futuras, o (False, mensaje_error) en caso contrario.
    """
    try:
        # Combinación de fecha y hora en un único objeto datetime
        # para realizar la comparación con el instante actual.
        fecha_hora_reserva = datetime.strptime(
            f"{fecha_str} {hora_str}",
            "%Y-%m-%d %H:%M"
        )

        ahora = datetime.now()

        # Se usa <= para rechazar también reservas en la hora exacta
        # en que se intenta realizar la operación.
        if fecha_hora_reserva <= ahora:
            return False, "No puedes reservar una hora que ya ha pasado"

        return True, ""

    except ValueError:
        # La hora recibida no tiene el formato esperado.
        return False, "La hora seleccionada no es válida"


def validar_telefono(telefono):
    """
    Comprueba que el número de teléfono introducido sea válido
    para el contexto de la aplicación.

    Se aplican dos reglas:
    - Debe contener únicamente dígitos numéricos.
    - Debe tener exactamente 9 dígitos, longitud estándar de los
      números de teléfono móvil en España.

    Parámetros:
        telefono (str): número de teléfono introducido por el
            usuario, posiblemente con espacios en los extremos.

    Retorno:
        tuple[bool, str]: (True, "") si el teléfono es válido,
        o (False, mensaje_error) en caso contrario.
    """
    # Se eliminan espacios en los extremos antes de validar
    # para no penalizar al usuario por espacios involuntarios.
    telefono_limpio = telefono.strip()

    if not telefono_limpio.isdigit():
        return False, "El teléfono solo puede contener números"

    if len(telefono_limpio) != 9:
        return False, "El teléfono debe tener 9 dígitos"

    return True, ""