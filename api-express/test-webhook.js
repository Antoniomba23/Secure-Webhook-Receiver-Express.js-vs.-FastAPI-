import crypto from 'crypto';
import dotenv from 'dotenv';
import process from 'process';

// Cargar las variables de entorno
dotenv.config();

const PORT = process.env.PORT || 3000;
const WEBHOOK_SECRET = process.env.WEBHOOK_SECRET || 'mi_clave_secreta_compartida_de_github';

async function lanzarPrueba() {
    console.log("Iniciando script de prueba para el Webhook...");

    // 1. Definimos un cuerpo (Payload) identico al que enviaria GitHub en un evento Push
    const payload = {
        repository: {
            name: "Weather-Integration-Application-Multi-Technology-"
        },
        pusher: {
            name: "Antoniomba23"
        },
        head_commit: {
            message: "Actualizacion de documentacion unificada en el repositorio"
        }
    };

    // Convertimos el objeto a una cadena JSON de texto exacta (serializacion)
    const rawBody = JSON.stringify(payload);

    // 2. Calculamos la firma criptografica de forma identica a como lo haria GitHub
    const hmac = crypto.createHmac('sha256', WEBHOOK_SECRET);
    const firmaCalculada = 'sha256=' + hmac.update(rawBody).digest('hex');

    console.log(`Firma generada localmente: ${firmaCalculada}`);

    // 3. Enviamos la peticion HTTP POST a nuestro receptor local usando fetch asincrono
    try {
        const respuesta = await fetch(`http://localhost:${PORT}/webhook`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'x-github-event': 'push',
                'x-hub-signature-256': firmaCalculada // Enviamos la firma en la cabecera de seguridad
            },
            body: rawBody // Enviamos el cuerpo exacto con el que calculamos la firma
        });

        const datosRespuesta = await respuesta.json();
        console.log(`Respuesta del servidor (Status ${respuesta.status}):`, datosRespuesta);

    } catch (error) {
        console.error("Error al conectar con el servidor receptor:", error.message);
    }
}

lanzarPrueba();
