# Secure Webhook Receiver (Express.js vs. FastAPI)

Este repositorio contiene dos implementaciones de un servidor receptor de Webhooks seguro, diseñado para emular la verificación de firmas criptográficas HMAC-SHA256 utilizadas por servicios como GitHub.

El objetivo del proyecto es comparar el procesamiento de cuerpos de peticiones en bruto (Raw Body) y la validación de firmas seguras contra ataques de temporización en Node.js (Express) y Python (FastAPI).

---

## Estructura del Repositorio

*   **api-express/**: Servidor receptor construido con Node.js y Express.js, utilizando criptografía nativa de Node (`crypto`).
*   **api-fastapi/**: Servidor receptor construido con Python y FastAPI, utilizando las librerías estándar `hmac` y `hashlib`.

---

## Comparativa Técnica de Implementación

### 1. Captura del Cuerpo en Bruto (Raw Body)
Para validar una firma criptográfica se requiere calcular el hash del cuerpo original exacto de la petición, sin ninguna modificación de formato o espaciado:
*   **Express.js:** Por defecto, `express.json()` parsea el cuerpo directamente a un objeto. Para evitar perder los bytes originales, se configura una función de verificación en el parser:
    ```javascript
    app.use(express.json({
        verify: (req, res, buf) => { req.rawBody = buf; }
    }));
    ```
*   **FastAPI:** Permite la lectura directa y asíncrona de los bytes en bruto de la petición utilizando la clase `Request`:
    ```python
    raw_body = await request.body()
    ```
    Este método es más directo y no requiere alterar los middlewares globales del framework.

### 2. Validación Segura contra Ataques de Temporización (Timing Attacks)
Una comparación de strings estándar (`==`) finaliza la ejecución de la CPU en el primer carácter incorrecto detectado. Un atacante puede medir estas variaciones de tiempo de respuesta (en milisegundos) para descifrar la firma carácter por carácter.
*   **Express.js:** Utiliza la función nativa de criptografía `crypto.timingSafeEqual(bufferA, bufferB)`. Requiere obligatoriamente que ambos buffers tengan la misma longitud.
*   **FastAPI:** Utiliza la función nativa de Python `hmac.compare_digest(stringA, stringB)`, que realiza la misma operación de tiempo constante a nivel de CPU.

---

## Instalación y Ejecución

### Requisito previo:
Configurar un archivo `.env` en cada carpeta con la variable `WEBHOOK_SECRET` con la contraseña compartida (secreto del Webhook).

### Versión Express.js (Node)
1. Entrar en `api-express` e instalar dependencias:
   ```bash
   npm install
   ```
2. Iniciar el servidor:
   ```bash
   npm start
   ```
3. *(Opcional para pruebas)* En otra terminal dentro de `api-express`, ejecutar el script simulador de GitHub:
   ```bash
   npm test
   ```

### Versión FastAPI (Python)
1. Entrar en `api-fastapi` e instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Iniciar el servidor:
   ```bash
   py -m uvicorn main:app --reload --port 8000
   ```
3. *(Opcional para pruebas)* En otra terminal dentro de `api-fastapi`, ejecutar el script simulador de GitHub:
   ```bash
   python test_webhook.py
   ```

---

## Flujo Criptográfico (HMAC-SHA256)

1. El emisor serializa el JSON y calcula la firma:
   $$\text{Firma} = \text{HMAC-SHA256}(\text{Raw Body}, \text{Secret Key})$$
2. El emisor envía la cabecera: `x-hub-signature-256: sha256=<hash_hexadecimal>`
3. El receptor recalcula localmente la firma sobre el `rawBody` y compara de forma segura contra la cabecera recibida.
