import os
import hmac
import hashlib
from fastapi import FastAPI, Request, HTTPException, Header, status
from dotenv import load_dotenv

# Cargar las variables de entorno desde el archivo .env
load_dotenv()

app = FastAPI(title="Receptor de Webhooks seguro en FastAPI")

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

@app.post("/webhook")
async def recibir_webhook(
    request: Request, 
    x_hub_signature_256: str = Header(None, alias="x-hub-signature-256")
):
    """
    Endpoint seguro para recibir notificaciones de Webhooks de GitHub.
    Valida la firma de cabecera HMAC-SHA256 de forma asincrona y segura.
    """
    # 1. Validamos que la cabecera con la firma este presente en la peticion
    if not x_hub_signature_256:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Acceso denegado: No se proporciono la firma x-hub-signature-256"
        )

    # 2. Validamos que tengamos configurada nuestra clave secreta local
    if not WEBHOOK_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno: El secreto del Webhook no esta configurado en el servidor"
        )

    # 3. Extraemos el cuerpo de la peticion en su formato original de bytes (raw body)
    # En FastAPI, esto es tan sencillo como llamar a 'await request.body()'
    raw_body = await request.body()

    # 4. Calculamos la firma criptografica de forma local usando hmac
    # Tanto la clave secreta como el cuerpo deben ser del tipo 'bytes' en Python
    clave_secreta_bytes = WEBHOOK_SECRET.encode('utf-8')
    
    hash_calculado = hmac.new(
        clave_secreta_bytes, 
        raw_body, 
        hashlib.sha256
    ).hexdigest()
    
    firma_local = f"sha256={hash_calculado}"

    # 5. Comparacion segura contra Ataques de Temporizacion (Timing Attacks):
    # La funcion 'hmac.compare_digest' garantiza que el tiempo de comparacion
    # de las dos cadenas sea constante, evitando fugas de informacion en CPU.
    if not hmac.compare_digest(x_hub_signature_256, firma_local):
        print("Advertencia: Intento de llamada con firma invalida rechazado.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Firma invalida: Peticion no autorizada"
        )

    # 6. Una vez autenticado, parseamos los datos a formato JSON para procesarlos
    datos = await request.json()

    # Obtenemos el tipo de evento de GitHub desde las cabeceras
    evento = request.headers.get("x-github-event", "push")
    
    print(f"\n--- NUEVO EVENTO DE WEBHOOK RECIBIDO: {evento.upper()} ---")

    if evento == "push":
        # Extraemos los datos de forma segura usando get
        repositorio = datos.get("repository", {}).get("name", "Desconocido")
        autor = datos.get("pusher", {}).get("name", "Anonimo")
        commit_msg = datos.get("head_commit", {}).get("message", "Sin mensaje")
        
        print(f"Repositorio: {repositorio}")
        print(f"Realizado por: {autor}")
        print(f"Mensaje del commit: {commit_msg}")
    else:
        print("Cuerpo del mensaje recibido:", datos)

    print("----------------------------------------------------\n")

    return {"mensaje": "Webhook procesado con exito"}
