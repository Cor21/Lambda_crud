from lambda_function import lambda_handler

evento = {
    "path": "/agregar",
    "httpMethod": "POST",
    "body": '{"nombre": "Ana Torres", "correo": "ana@example.com"}'
}

print(lambda_handler(evento, None))
