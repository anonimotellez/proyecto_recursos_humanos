from conexion import conectar


def insertar_registros(datos: dict):

    conexion = conectar()
    cursor = conexion.cursor()

    try:
        # 1. Buscar el país; si no existe, insertarlo
        cursor.execute(
            "SELECT pais_id FROM paises WHERE pais_nombre = %s ORDER BY pais_id LIMIT 1",
            (datos["pais_nombre"],)
        )

        fila = cursor.fetchone()

        if fila:
            pais_id = fila[0]
        else:
            cursor.execute(
                """
                INSERT INTO paises (pais_nombre)
                VALUES (%s)
                RETURNING pais_id
                """,
                (datos["pais_nombre"],)
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception("No se pudo obtener el ID del país")

            pais_id = resultado[0]


        # 2. Buscar la ciudad dentro del país; si no existe, insertarla
        cursor.execute(
            """
            SELECT ciudad_id
            FROM ciudades
            WHERE pais_id = %s AND ciudad_nombre = %s
            ORDER BY ciudad_id
            LIMIT 1
            """,
            (pais_id, datos["ciudad_nombre"])
        )

        fila = cursor.fetchone()

        if fila:
            ciudad_id = fila[0]
        else:
            cursor.execute(
                """
                INSERT INTO ciudades (pais_id, ciudad_nombre)
                VALUES (%s, %s)
                RETURNING ciudad_id
                """,
                (pais_id, datos["ciudad_nombre"])
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception("No se pudo obtener el ID de la ciudad")

            ciudad_id = resultado[0]


        # 3. Buscar la localización dentro de la ciudad; si no existe, insertarla
        cursor.execute(
            """
            SELECT localiz_id
            FROM localizaciones
            WHERE ciudad_id = %s AND localiz_direccion = %s
            ORDER BY localiz_id
            LIMIT 1
            """,
            (ciudad_id, datos["localiz_direccion"])
        )

        fila = cursor.fetchone()

        if fila:
            localiz_id = fila[0]
        else:
            cursor.execute(
                """
                INSERT INTO localizaciones (ciudad_id, localiz_direccion)
                VALUES (%s, %s)
                RETURNING localiz_id
                """,
                (ciudad_id, datos["localiz_direccion"])
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception("No se pudo obtener el ID de la localización")

            localiz_id = resultado[0]


        # 4. Buscar el departamento; si no existe, insertarlo
        cursor.execute(
            """
            SELECT departamento_id
            FROM departamentos
            WHERE departamento_nombre = %s
            ORDER BY departamento_id
            LIMIT 1
            """,
            (datos["departamento_nombre"],)
        )

        fila = cursor.fetchone()

        if fila:
            departamento_id = fila[0]
        else:
            cursor.execute(
                """
                INSERT INTO departamentos (departamento_nombre)
                VALUES (%s)
                RETURNING departamento_id
                """,
                (datos["departamento_nombre"],)
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception("No se pudo obtener el ID del departamento")

            departamento_id = resultado[0]


        # 5. Buscar el cargo; si no existe, insertarlo
        cursor.execute(
            """
            SELECT cargo_id
            FROM cargos
            WHERE cargo_nombre = %s
            ORDER BY cargo_id
            LIMIT 1
            """,
            (datos["cargo_nombre"],)
        )

        fila = cursor.fetchone()

        if fila:
            cargo_id = fila[0]
        else:
            cursor.execute(
                """
                INSERT INTO cargos (
                    cargo_nombre,
                    cargo_sueldo_minimo,
                    cargo_sueldo_maximo
                )
                VALUES (%s, %s, %s)
                RETURNING cargo_id
                """,
                (
                    datos["cargo_nombre"],
                    datos["cargo_sueldo_minimo"],
                    datos["cargo_sueldo_maximo"]
                )
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception("No se pudo obtener el ID del cargo")

            cargo_id = resultado[0]


        # 6. Insertar el empleado (siempre es un registro nuevo)
        cursor.execute(
            """
            INSERT INTO empleados (
                primer_nombre,
                segundo_nombre,
                email,
                fecha_nacimiento,
                sueldo,
                comision,
                cargo_id,
                gerente_id,
                departamento_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING empleado_id
            """,
            (
                datos["primer_nombre"],
                datos["segundo_nombre"],
                datos["email"],
                datos["fecha_nacimiento"],
                datos["sueldo"],
                datos["comision"],
                cargo_id,
                datos["gerente_id"],
                departamento_id
            )
        )

        resultado = cursor.fetchone()

        if resultado is None:
            raise Exception("No se pudo obtener el ID del empleado")

        empleado_id = resultado[0]


        conexion.commit()

        return {
            "mensaje": "Registros insertados correctamente",
            "pais_id": pais_id,
            "ciudad_id": ciudad_id,
            "localiz_id": localiz_id,
            "departamento_id": departamento_id,
            "cargo_id": cargo_id,
            "empleado_id": empleado_id
        }

    except Exception as error:
        conexion.rollback()
        return {"error": str(error)}

    finally:
        cursor.close()
        conexion.close()


def consultar_empleado(empleado_id):
    try:
        empleado_id = int(empleado_id)
    except (TypeError, ValueError):
        return {"error": "Debes enviar un ID numérico de empleado"}

    conexion = conectar()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            SELECT
                e.empleado_id,
                e.primer_nombre,
                e.segundo_nombre,
                e.email,
                e.fecha_nacimiento,
                e.sueldo,
                e.comision,
                e.gerente_id,
                c.cargo_nombre,
                d.departamento_nombre,
                e.activo
            FROM empleados e
            JOIN cargos c ON c.cargo_id = e.cargo_id
            JOIN departamentos d ON d.departamento_id = e.departamento_id
            WHERE e.empleado_id = %s
            """,
            (empleado_id,)
        )

        fila = cursor.fetchone()

        if fila is None:
            return {
                "mensaje": "No se encontró el empleado"
            }

        empleado = {
            "empleado_id": fila[0],
            "primer_nombre": fila[1],
            "segundo_nombre": fila[2],
            "email": fila[3],
            "fecha_nacimiento": fila[4].isoformat(),
            "sueldo": float(fila[5]),
            "comision": float(fila[6]) if fila[6] is not None else None,
            "gerente_id": fila[7],
            "cargo_nombre": fila[8],
            "departamento_nombre": fila[9],
            "activo": fila[10]
        }

        return {
            "mensaje": "Empleado encontrado",
            "empleado": empleado
        }

    except Exception as error:
        return {"error": str(error)}

    finally:
        cursor.close()
        conexion.close()
        
def retirar_empleado(empleado_id):
    
    try:
        empleado_id = int(empleado_id)
    except (TypeError, ValueError):
        return {"error": "Debes enviar un ID numérico de empleado"}
    
    conexion = conectar()
    cursor = conexion.cursor()

    try:
        # 1. Consultar los datos del empleado
        cursor.execute(
            """
            SELECT cargo_id, departamento_id, activo
            FROM empleados
            WHERE empleado_id = %s
            """,
            (empleado_id,)
        )

        empleado = cursor.fetchone()

        if empleado is None:
            return {"error": "No se encontró el empleado"}

        cargo_id = empleado[0]
        departamento_id = empleado[1]
        activo = empleado[2]

        if not activo:
            return {"mensaje": "El empleado ya está retirado"}

        # 2. Registrar el retiro en histórico
        cursor.execute(
            """
            INSERT INTO historico (
                empleado_id,
                emphist_fecha_retiro,
                emphist_cargo_id,
                emphist_dpto_id
            )
            VALUES (%s, CURRENT_DATE, %s, %s)
            """,
            (empleado_id, cargo_id, departamento_id)
        )

        # 3. Marcar al empleado como retirado
        cursor.execute(
            """
            UPDATE empleados
            SET activo = FALSE
            WHERE empleado_id = %s
            """,
            (empleado_id,)
        )

        conexion.commit()

        return {
            "mensaje": "Empleado retirado correctamente",
            "empleado_id": empleado_id
        }

    except Exception as error:
        conexion.rollback()
        return {"error": str(error)}

    finally:
        cursor.close()
        conexion.close()



def actualizar_empleado(empleado_id: int, datos: dict):
    conexion = conectar()
    cursor = conexion.cursor()

    try:
        # 1. Comprobar que el empleado existe y está activo
        cursor.execute(
            """
            SELECT empleado_id
            FROM empleados
            WHERE empleado_id = %s AND activo = TRUE
            """,
            (empleado_id,)
        )

        empleado = cursor.fetchone()

        if empleado is None:
            return {
                "error": "No se encontró un empleado activo con ese ID"
            }

        # 2. Buscar el país por nombre; si no existe, detener el proceso
        cursor.execute(
            """
            SELECT pais_id
            FROM paises
            WHERE pais_nombre = %s
            ORDER BY pais_id
            LIMIT 1
            """,
            (datos["pais_nombre"],)
        )

        fila = cursor.fetchone()

        if fila is None:
            return {"error": "No se encontró el país indicado"}

        pais_id = fila[0]

        # 3. Buscar la ciudad por nombre; si no existe, crearla
        cursor.execute(
            """
            SELECT ciudad_id
            FROM ciudades
            WHERE pais_id = %s AND ciudad_nombre = %s
            ORDER BY ciudad_id
            LIMIT 1
            """,
            (
                pais_id,
                datos["ciudad_nombre"]
            )
        )

        fila = cursor.fetchone()

        if fila:
            ciudad_id = fila[0]
        else:
            cursor.execute(
                """
                INSERT INTO ciudades (pais_id, ciudad_nombre)
                VALUES (%s, %s)
                RETURNING ciudad_id
                """,
                (
                    pais_id,
                    datos["ciudad_nombre"]
                )
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception("No se pudo obtener el ID de la ciudad")

            ciudad_id = resultado[0]

        # 4. Buscar la localización por dirección; si no existe, crearla
        cursor.execute(
            """
            SELECT localiz_id
            FROM localizaciones
            WHERE ciudad_id = %s AND localiz_direccion = %s
            ORDER BY localiz_id
            LIMIT 1
            """,
            (
                ciudad_id,
                datos["localiz_direccion"]
            )
        )

        fila = cursor.fetchone()

        if fila:
            localiz_id = fila[0]
        else:
            cursor.execute(
                """
                INSERT INTO localizaciones (ciudad_id, localiz_direccion)
                VALUES (%s, %s)
                RETURNING localiz_id
                """,
                (
                    ciudad_id,
                    datos["localiz_direccion"]
                )
            )

            resultado = cursor.fetchone()

            if resultado is None:
                raise Exception("No se pudo obtener el ID de la localización")

            localiz_id = resultado[0]

        # 5. Actualizar la localización del empleado
        cursor.execute(
            """
            UPDATE empleados
            SET localiz_id = %s
            WHERE empleado_id = %s
            """,
            (localiz_id, empleado_id)
        )

        conexion.commit()

        return {
            "mensaje": "Empleado actualizado correctamente",
            "empleado_id": empleado_id,
            "ciudad_id": ciudad_id,
            "localiz_id": localiz_id
        }

    except Exception as error:
        conexion.rollback()
        return {"error": str(error)}

    finally:
        cursor.close()
        conexion.close()
