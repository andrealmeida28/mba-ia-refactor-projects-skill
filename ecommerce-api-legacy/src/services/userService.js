const { withTransaction } = require('../database/transaction');
const { NotFoundError } = require('../utils/errors');

class UserService {
    constructor({ db, users }) {
        this.db = db;
        this.users = users;
    }

    // Política aprovada (F-09): anonimizar, preservando matrículas e pagamentos.
    async deleteUser(id) {
        await withTransaction(this.db, async () => {
            const changes = await this.users.anonymize(id);
            if (changes === 0) throw new NotFoundError('Usuário não encontrado');
        });
    }
}

module.exports = UserService;
