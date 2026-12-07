const fs = require('fs');
const path = require('path');

// .env local opcional (sem dependência nova: recurso nativo do Node >= 20.12)
const envFile = path.resolve(__dirname, '..', '..', '.env');
if (fs.existsSync(envFile) && typeof process.loadEnvFile === 'function') {
    process.loadEnvFile(envFile);
}

const config = Object.freeze({
    nodeEnv: process.env.NODE_ENV || 'development',
    port: Number(process.env.PORT || 3000),
    databasePath: process.env.DATABASE_PATH || ':memory:',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
    adminApiToken: process.env.ADMIN_API_TOKEN || '',
    logLevel: process.env.LOG_LEVEL || 'info',
});

if (config.nodeEnv === 'production') {
    for (const [key, name] of [['paymentGatewayKey', 'PAYMENT_GATEWAY_KEY'], ['adminApiToken', 'ADMIN_API_TOKEN']]) {
        if (!config[key]) throw new Error(`${name} é obrigatória em produção`);
    }
}

module.exports = config;
