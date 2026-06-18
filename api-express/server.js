import express from 'express';
import crypto from 'crypto';
import dotenv from 'dotenv';
import process from 'process';

// Cargar las variables de entorno desde el archivo .env
dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;
const WEBHOOK_SECRET = process.env.WEBHOOK_SECRET;

// Middleware de lectura JSON personalizado:
// Modificamos express.json para guardar una copia exacta de los bytes originales (Buffer)
// en la propiedad 'req.rawBody'. Esto es indispensable para calcular la firma criptografica.
app.use(express.json({
    verify: (req, res, buf) => {
        req.rawBody = buf;
    }
}));

// ==========================================================================
// ENDPOINT: Receptor de Webhooks de GitHub (POST /webhook)
// ==========================================================================
app.post('/webhook', (req, res) => {
    // 1. Obtener la firma enviada por GitHub en las cabeceras HTTP
    const firmaGitHub = req.headers['x-hub-signature-256'];

    if (!firmaGitHub) {
        return res.status(401).json({ error: "Acceso denegado: No se proporciono la firma x-hub-signature-256" });
    }

    // 2. Validar que tengamos configurada nuestra clave secreta local
    if (!WEBHOOK_SECRET) {
        return res.status(500).json({ error: "Error interno: El secreto del Webhook no esta configurado en el servidor" });
    }

    // 3. Calcular la firma criptografica localmente usando HMAC-SHA256
    const hmac = crypto.createHmac('sha256', WEBHOOK_SECRET);
    
    // Alimentamos el hash con los bytes puros de la peticion (rawBody)
    const firmaCalculada = 'sha256=' + hmac.update(req.rawBody).digest('hex');

    // 4. Comparacion segura contra Ataques de Temporizacion (Timing Attacks):
    // Convertimos ambas firmas a Buffers de Node.js
    const bufferRecibido = Buffer.from(firmaGitHub, 'utf-8');
    const bufferCalculado = Buffer.from(firmaCalculada, 'utf-8');

    // timingSafeEqual garantiza que la comparacion tarde exactamente el mismo tiempo en la CPU
    // sin importar si los caracteres iniciales coinciden o no, evitando que un atacante deduzca la firma.
    const esValido = bufferRecibido.length === bufferCalculado.length && 
                     crypto.timingSafeEqual(bufferRecibido, bufferCalculado);

    if (!esValido) {
        console.log("Advertencia: Intento de llamada con firma invalida rechazado.");
        return res.status(401).json({ error: "Firma invalida: Peticion no autorizada" });
    }

    // 5. Procesar los datos una vez verificado que es legitimo
    const evento = req.headers['x-github-event'] || 'push';
    console.log(`\n--- NUEVO EVENTO DE WEBHOOK RECIBIDO: ${evento.toUpperCase()} ---`);
    
    const datos = req.body;

    // Si simulamos un evento de Push de GitHub
    if (evento === 'push') {
        const nombreRepo = datos.repository?.name || 'Desconocido';
        const autor = datos.pusher?.name || 'Anonimo';
        const ultimoCommit = datos.head_commit?.message || 'Sin mensaje';
        
        console.log(`Repositorio: ${nombreRepo}`);
        console.log(`Realizado por: ${autor}`);
        console.log(`Mensaje del commit: ${ultimoCommit}`);
    } else {
        // Para cualquier otro tipo de evento
        console.log("Cuerpo del mensaje recibido:", JSON.stringify(datos, null, 2));
    }
    
    console.log("----------------------------------------------------\n");

    // Devolvemos un OK (200) rapido al emisor para informarle que procesamos los datos
    res.status(200).json({ mensaje: "Webhook procesado con exito" });
});

// Arrancamos el servidor
app.listen(PORT, () => {
    console.log(`Servidor receptor de Webhooks corriendo en http://localhost:${PORT}`);
});
