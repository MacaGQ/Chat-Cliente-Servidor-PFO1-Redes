import socket
import sqlite3
import datetime
import threading

# Información
host = 'localhost'
puerto = 5000
base_datos = 'mensajes.db'
tabla_db = 'mensajes'

# Función para inicializar el Socket
def inicializar_socket():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Configuración con host y puerto
    server_socket.bind((host, puerto))
    server_socket.listen(5)
    print(f"Servidor escuchando en el puerto {puerto}")
    
    return server_socket

# Función para guardar el mensaje en la base de datos de SQLite
def guardar_en_db(contenido, fecha_envio, ip_cliente):
    try:
        conexion_db = sqlite3.connect(base_datos)
        cursor = conexion_db.cursor()

        # Chequear si la tabla existe
        query = "SELECT count(*) FROM sqlite_master WHERE type='table' AND name=?"

        cursor.execute(query, (tabla_db,))
        resultado = cursor.fetchone()

        if resultado[0] == 0:
            # Crear la tabla si no existe
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mensajes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contenido TEXT NOT NULL,
                    fecha_envio TEXT NOT NULL,
                    ip_cliente TEXT NOT NULL
                )
            ''')

        # Insertar el mensaje en la tabla
        cursor.execute('''
            INSERT INTO mensajes (contenido, fecha_envio, ip_cliente) VALUES (?, ?, ?)
        ''', (contenido, fecha_envio, ip_cliente))
        
        print('Mensaje guardado')

        conexion_db.commit()
        conexion_db.close()
    except sqlite3.Error as e:
        print(f"Error al guardar en la base de datos: {e}")

# Funcion para responder al cliente
def responder_cliente(conexion, mensaje, timestamp):
    respuesta = f"Mensaje recibido: {timestamp}"
    conexion.send(respuesta.encode())

# Funcion principal para recibir los mensajes, guardar en la base de datos y responder al cliente
def recibir_mensaje(conexion):
    try:
        with conexion:
            while True:
                mensaje = conexion.recv(1024).decode()
                if not mensaje:
                    break

                timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # Guardar el mensaje en la base de datos con la IP del cliente, fecha y hora
                guardar_en_db(mensaje, timestamp, conexion.getpeername()[0])   

                # Responder al cliente
                responder_cliente(conexion, mensaje, timestamp)   
    except Exception as e:
        print(f"Error del servidor: {e}")


# Función para aceptar conexiones en loop
def aceptar_conexiones(socket):
    try:
        while True:
            conexion, direccion = socket.accept()
            print(f"Conexion establecida con {direccion}")

            thread = threading.Thread(target=recibir_mensaje, args=(conexion,))
            thread.start()  

    finally:
        print("Cerrando Socket")
        socket.close()          

# Funcion para ejecutar el servidor
def servidor():
    try:
        socket = inicializar_socket()
        aceptar_conexiones(socket)

    except Exception as e:
        print(f"Error en el servidor: {e}")

if __name__ == '__main__':
    servidor()