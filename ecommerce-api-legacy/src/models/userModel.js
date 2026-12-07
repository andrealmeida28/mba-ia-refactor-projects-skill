const { run, get } = require('../database/connection');

class UserModel {
    constructor(db) { this.db = db; }

    findActiveByEmail(email) {
        return get(this.db, 'SELECT id FROM users WHERE email = ? AND deleted_at IS NULL', [email]);
    }

    findActiveById(id) {
        return get(this.db, 'SELECT id FROM users WHERE id = ? AND deleted_at IS NULL', [id]);
    }

    async create({ name, email, passwordHash }) {
        const { lastID } = await run(this.db, 'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
        return lastID;
    }

    // Exclusão por anonimização: preserva matrículas e pagamentos (dados financeiros).
    async anonymize(id) {
        const { changes } = await run(this.db,
            "UPDATE users SET name = NULL, email = NULL, pass = NULL, deleted_at = datetime('now') WHERE id = ? AND deleted_at IS NULL",
            [id]);
        return changes;
    }
}

module.exports = UserModel;
