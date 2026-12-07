const { NotFoundError } = require('../utils/errors');

function createUserController({ userService }) {
    return {
        async remove(req, res) {
            const id = Number(req.params.id);
            if (!Number.isInteger(id) || id <= 0) throw new NotFoundError('Usuário não encontrado');
            await userService.deleteUser(id);
            res.send('Usuário deletado. Dados pessoais anonimizados; matrículas e pagamentos preservados.');
        },
    };
}

module.exports = { createUserController };
