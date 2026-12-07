const { run } = require('./connection');

// A conexão SQLite é única por processo: as transações são enfileiradas
// para que escritas de requisições concorrentes não se misturem.
const queues = new WeakMap();

function withTransaction(db, work) {
    const exec = async () => {
        await run(db, 'BEGIN');
        try {
            const result = await work();
            await run(db, 'COMMIT');
            return result;
        } catch (err) {
            await run(db, 'ROLLBACK');
            throw err;
        }
    };
    const previous = queues.get(db) || Promise.resolve();
    const current = previous.then(exec, exec);
    queues.set(db, current.catch(() => {}));
    return current;
}

module.exports = { withTransaction };
