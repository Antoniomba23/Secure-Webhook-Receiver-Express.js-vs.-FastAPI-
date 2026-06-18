import os
import json
import hmac
import hashlib
import urllib.request
import urllib.error
from dotenv import load_dotenv

# Cargar las variables de entorno
load_dotenv()

PORT = os.getenv("PORT", "8000")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "mi_clave_secreta_compartida_de_github")

def lanzar_prueba():
    print("Iniciando script de prueba para el Webhook en FastAPI...")

    # 1. Definimos el cuerpo (Payload) simulado
    payload = {
        "repository": {
            "name": "Weather-Integration-Application-Multi-Technology-"
        },
        "pusher": {
            "name": "Antoniomba23"
        },
        "head_commit": {
            "message": "Actualizacion de documentacion unificada en el repositorio"
        }
    }

    # Serializamos a string JSON de texto plano y lo convertimos a bytes (UTF-8)
    raw_body_bytes = json.dumps(payload).encode('utf-8')

    # 2. Calculamos la firma criptografica localmente usando HMAC-SHA256
    secret_bytes = WEBHOOK_SECRET.encode('utf-8')
    hash_calculado = hmac.new(secret_bytes, raw_body_bytes, hashlib.sha256).hexdigest()
    firma = f"sha256={hash_calculado}"

    print(f"Firma generada localmente: {firma}")

    # 3. Configuramos y enviamos la peticion usando la libreria urllib nativa de Python
    url = f"http://localhost:{PORT}/webhook"
    
    cabeceras = {
        "Content-Type": "application/json",
        "x-github-event": "push",
        "x-hub-signature-256": firma
    }

    # Creamos el objeto Request de urllib
    req = urllib.request.Request(url, data=raw_body_bytes, headers=cabeceras, method='POST')

    try:
        # Enviamos la peticion asincrona/sincrona de red
        with urllib.request.urlopen(req) as respuesta:
            codigo = respuesta.getcode()
            cuerpo_respuesta = respuesta.read().decode('utf-8')
            datos_respuesta = json.loads(cuerpo_respuesta)
            print(f"Respuesta del servidor (Status {codigo}): {datos_respuesta}")
            
    except urllib.error.HTTPError as e:
        cuerpo_error = e.read().decode('utf-8')
        print(f"Error HTTP del servidor (Status {e.code}): {cuerpo_error}")
    except Exception as e:
        print(f"Error al conectar con el servidor receptor: {e}")

if __name__ == "__main__":
    lanzar_prueba()
