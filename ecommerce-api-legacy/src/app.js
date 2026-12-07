const config = require('./config');
const { createApp } = require('./createApp');
const { createLogger } = require('./utils/logger');

const logger = createLogger(config.logLevel);

createApp({ config, logger })
    .then(({ app }) => {
        app.listen(config.port, () => {
            console.log(`Frankenstein LMS rodando na porta ${config.port}...`);
        });
    })
    .catch((err) => {
        logger.error('Falha ao iniciar a aplicação', { error: err.message });
        process.exit(1);
    });
