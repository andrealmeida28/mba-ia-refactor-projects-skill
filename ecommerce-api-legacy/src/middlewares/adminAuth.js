const crypto = require('crypto');
const { UnauthorizedError } = require('../utils/errors');

function tokensMatch(received, expected) {
    const a = crypto.createHash('sha256').update(received).digest();
    const b = crypto.createHash('sha256').update(expected).digest();
    return crypto.timingSafeEqual(a, b);
}

// Sem ADMIN_API_TOKEN configurado, as rotas administrativas negam acesso (deny by default).
function requireAdmin(adminToken) {
    return (req, res, next) => {
        const header = req.get('authorization') || '';
        const token = header.startsWith('Bearer ') ? header.slice(7).trim() : '';
        if (!adminToken || !token || !tokensMatch(token, adminToken)) {
            return next(new UnauthorizedError('Não autorizado'));
        }
        next();
    };
}

module.exports = { requireAdmin };
