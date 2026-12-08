import json
import socket

from operaciones import (
    actualizar_empleado,
    consultar_empleado,
    insertar_registros,
    retirar_empleado,
)

HOST = "127.0.0.1"
PORT = 5000

MENU = (
    "\n=== Menú ===\n"
    "1. Insertar registros\n"
    "2. Consultar empleados\n"
    "3. Retirar empleado\n"
    "4. Actualizar empleado\n"
    "5. Salir\n"
    "Elige una opción: "
)


def enviar(cliente, obj):
    cliente.sendall((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))


def recibir(cliente):
    datos = b""
    while not datos.endswith(b"\n"):
        parte = cliente.recv(4096)
        if not parte:
            return None
        datos += parte
    return json.loads(datos.decode("utf-8"))


def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen()

    print(f"Servidor escuchando en {HOST}:{PORT}")

    cliente, direccion = servidor.accept()
    print(f"Cliente conectado desde: {direccion}")

    try:
        while True:
            enviar(cliente, {"tipo": "menu", "texto": MENU})
            peticion = recibir(cliente)

            if peticion is None or peticion.get("opcion") == "5":
                break

            if peticion.get("opcion") == "1":
                datos = recibir(cliente)
                if datos is None:
                    break
                print(f"Datos recibidos: {datos}")

                try:
                    resultado = insertar_registros(datos)
                except Exception as error:
                    resultado = {"error": str(error)}

                enviar(cliente, {"tipo": "resultado", "datos": resultado})

            elif peticion.get("opcion") == "2":
                consulta = recibir(cliente)
                if consulta is None:
                    break
                print(f"Consulta recibida: {consulta}")

                try:
                    resultado = consultar_empleado(consulta.get("filtro", ""))
                except Exception as error:
                    resultado = {"error": str(error)}

                enviar(cliente, {"tipo": "resultado", "datos": resultado})
            elif peticion.get("opcion") == "3":
                consulta = recibir(cliente)
                if consulta is None:
                    break
                print(f"Consulta recibida: {consulta}")

                try:
                    resultado = retirar_empleado(consulta.get("filtro", ""))
                except Exception as error:
                    resultado = {"error": str(error)}

                enviar(cliente, {"tipo": "resultado", "datos": resultado})
            elif peticion.get("opcion") == "4":
                datos = recibir(cliente)
                if datos is None:
                    break
                print(f"Datos recibidos: {datos}")

                try:
                    resultado = actualizar_empleado(
                        datos.get("empleado_id"),
                        datos
                    )
                except Exception as error:
                    resultado = {"error": str(error)}

                enviar(cliente, {"tipo": "resultado", "datos": resultado})
            else:
                enviar(cliente, {"tipo": "error", "texto": "Opción inválida"})
    except (ConnectionResetError, ConnectionAbortedError):
        print("El cliente cerró la conexión de forma inesperada")
    finally:
        cliente.close()
        servidor.close()
        print("Servidor cerrado")


if __name__ == "__main__":
    main()
