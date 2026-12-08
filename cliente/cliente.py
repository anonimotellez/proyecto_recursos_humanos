import json
import socket

HOST = "127.0.0.1"
PORT = 5000

# (nombre del campo, tipo, es opcional)
CAMPOS = [
    ("pais_nombre", str, False),
    ("ciudad_nombre", str, False),
    ("localiz_direccion", str, False),
    ("departamento_nombre", str, False),
    ("cargo_nombre", str, False),
    ("cargo_sueldo_minimo", float, False),
    ("cargo_sueldo_maximo", float, False),
    ("primer_nombre", str, False),
    ("segundo_nombre", str, True),
    ("email", str, False),
    ("fecha_nacimiento", str, False),  # formato YYYY-MM-DD
    ("sueldo", float, False),
    ("comision", float, True),
    ("gerente_id", int, True),
]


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


def pedir_datos():
    datos = {}

    for nombre, tipo, opcional in CAMPOS:
        while True:
            valor = input(f"  {nombre}: ").strip()

            if not valor:
                if opcional:
                    datos[nombre] = None
                    break
                print("    Este campo es obligatorio.")
                continue

            try:
                datos[nombre] = tipo(valor)
                break
            except ValueError:
                print(f"    Valor inválido, se esperaba {tipo.__name__}.")

    return datos


def pedir_entero(mensaje):
    while True:
        valor = input(mensaje).strip()
        try:
            return int(valor)
        except ValueError:
            print("    Debe ser un número entero.")


def mostrar_resultado(datos):
    if "error" in datos:
        print(f"\nError: {datos['error']}")
        return

    # Respuesta de una consulta
    empleado = datos.get("empleado")

    if empleado:
        nombre = f"{empleado['primer_nombre']} {empleado['segundo_nombre'] or ''}".strip()
        print(f"\nEmpleado encontrado (ID {empleado['empleado_id']}): {nombre}")
        print(f"  Email: {empleado['email']}")
        print(f"  Fecha de nacimiento: {empleado['fecha_nacimiento']}")
        print(f"  Sueldo: {empleado['sueldo']}  Comisión: {empleado['comision']}")
        print(f"  Cargo: {empleado['cargo_nombre']}")
        print(f"  Departamento: {empleado['departamento_nombre']}")
        print(f"  Gerente ID: {empleado['gerente_id']}")
        print(f"  Activo: {empleado['activo']}")
        return

    if "empleado" in datos:
        print("\nNo se encontró el empleado.")
        return

    # Respuesta de una inserción
    print("\nResultado:")
    for clave, valor in datos.items():
        print(f"  {clave}: {valor}")


def main():
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.connect((HOST, PORT))

    try:
        while True:
            respuesta = recibir(cliente)
            if respuesta is None:
                print("El servidor cerró la conexión.")
                break

            tipo = respuesta.get("tipo")

            if tipo == "menu":
                opcion = input(respuesta["texto"]).strip()
                enviar(cliente, {"opcion": opcion})

                if opcion == "5":
                    print("Hasta luego.")
                    break

                if opcion == "1":
                    print("Ingresa los datos del nuevo registro:")
                    enviar(cliente, pedir_datos())

                elif opcion == "2":
                    filtro = input("ID del empleado: ").strip()
                    enviar(cliente, {"filtro": filtro})
                    
                elif opcion == "3":
                    filtro = input("ID del empleado a retirar: ").strip()
                    enviar(cliente, {"filtro": filtro})

                elif opcion == "4":
                    empleado_id = pedir_entero("ID del empleado a actualizar: ")

                    pais_nombre = input("País: ").strip()
                    while not pais_nombre:
                        print("    El país es obligatorio.")
                        pais_nombre = input("País: ").strip()

                    ciudad_nombre = input("Ciudad: ").strip()
                    while not ciudad_nombre:
                        print("    La ciudad es obligatoria.")
                        ciudad_nombre = input("Ciudad: ").strip()

                    localiz_direccion = input("Dirección: ").strip()
                    while not localiz_direccion:
                        print("    La dirección es obligatoria.")
                        localiz_direccion = input("Dirección: ").strip()

                    enviar(cliente, {
                        "empleado_id": empleado_id,
                        "pais_nombre": pais_nombre,
                        "ciudad_nombre": ciudad_nombre,
                        "localiz_direccion": localiz_direccion,
                    })

            elif tipo == "resultado":
                mostrar_resultado(respuesta["datos"])

            elif tipo == "error":
                print(f"Error del servidor: {respuesta['texto']}")
    finally:
        cliente.close()


if __name__ == "__main__":
    main()
