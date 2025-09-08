import socket

# Información
host = 'localhost'
puerto = 5000
palabra_salida = 'exito'

# Funcion para enviar mensajes al servidor
def enviar_mensaje():
    cliente_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente_socket.connect((host, puerto))

    while True:
        # Ingresar mensaje
        mensaje = input(f"Ingresa un mensaje, escribe '{palabra_salida}' para salir: ")

        # Si se escribe la palabra de salida sale del programa
        if mensaje.lower() == palabra_salida:
            break

        # Enviar mensaje
        cliente_socket.send(mensaje.encode())

        # Respuesta del servidor
        respuesta = cliente_socket.recv(1024).decode()
        print("Respuesta del servidor: ", respuesta)

    cliente_socket.close()

if __name__ == "__main__":
    enviar_mensaje()