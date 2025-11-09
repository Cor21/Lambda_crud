import json
import boto3
import uuid
from botocore.exceptions import ClientError

dynamodb = boto3.resource('dynamodb', region_name='us-east-2')
tabla = dynamodb.Table('usuarios')

def lambda_handler(event, context):
    try:
        print(json.dumps(event))

        http_method = event["requestContext"]["http"]["method"]
        path = event["rawPath"]
        path_params = event.get("pathParameters") or {}
        
        try:
            body = json.loads(event.get("body", "{}")) if event.get("body") else {}
        except json.JSONDecodeError:
            return response(400, {"mensaje": "Error en el formato del cuerpo JSON"})

        # --- CREAR (POST /api/usuarios)
        if http_method == "POST" and path.endswith("/usuarios"):
            id_usuario = str(uuid.uuid4())
            nombre = body.get("nombre")
            correo = body.get("correo")

            if not nombre or not correo:
                return response(400, {"mensaje": "Faltan campos requeridos: nombre y correo"})

            tabla.put_item(Item={
                "id_usuario": id_usuario,
                "nombre": nombre,
                "correo": correo
            })
            return response(200, {"mensaje": "Usuario creado exitosamente", "id_usuario": id_usuario})

        # --- OBTENER TODOS (GET /api/usuarios)
        elif http_method == "GET" and path.endswith("/usuarios"):
            resultado = tabla.scan()
            return response(200, resultado.get("Items", []))

        # --- OBTENER UNO (GET /api/usuarios/{id})
        elif http_method == "GET" and "id" in path_params:
            id_usuario = path_params["id"]
            resultado = tabla.get_item(Key={"id_usuario": id_usuario})
            if "Item" in resultado:
                return response(200, resultado["Item"])
            else:
                return response(404, {"mensaje": "Usuario no encontrado"})

        # --- ACTUALIZAR (PUT /api/usuarios/{id})
        elif http_method == "PUT" and "id" in path_params:
            id_usuario = path_params["id"]
            nombre = body.get("nombre")
            correo = body.get("correo")

            if not nombre and not correo:
                return response(400, {"mensaje": "Debe proporcionar al menos un campo para actualizar"})

            update_expression = "set "
            expression_values = {}
            if nombre:
                update_expression += "nombre = :n, "
                expression_values[":n"] = nombre
            if correo:
                update_expression += "correo = :c, "
                expression_values[":c"] = correo
            update_expression = update_expression.rstrip(", ")

            tabla.update_item(
                Key={"id_usuario": id_usuario},
                UpdateExpression=update_expression,
                ExpressionAttributeValues=expression_values
            )
            return response(200, {"mensaje": "Usuario actualizado correctamente"})

        # --- ELIMINAR (DELETE /api/usuarios/{id})
        elif http_method == "DELETE" and "id" in path_params:
            id_usuario = path_params["id"]
            tabla.delete_item(Key={"id_usuario": id_usuario})
            return response(200, {"mensaje": "Usuario eliminado correctamente"})

        # --- RUTA INVÁLIDA ---
        else:
            return response(400, {"mensaje": "Solicitud no válida o ruta incorrecta"})

    # --- ERRORES DE AWS O DYNAMODB ---
    except ClientError as e:
        return response(500, {"mensaje": "Error en DynamoDB", "detalle": str(e)})

    # --- ERRORES DE CLAVE O ESTRUCTURA DEL EVENTO ---
    except KeyError as e:
        return response(400, {"mensaje": f"Falta un parámetro en el evento: {str(e)}"})

    # --- CUALQUIER OTRO ERROR GENERAL ---
    except Exception as e:
        return response(500, {"mensaje": "Error interno del servidor", "detalle": str(e)})


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body, ensure_ascii=False)
    }
