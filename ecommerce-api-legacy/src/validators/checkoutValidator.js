const { ValidationError } = require('../utils/errors');

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const CARD_PATTERN = /^\d+$/;

const isNonEmptyString = (v) => typeof v === 'string' && v.trim() !== '';

// Traduz o contrato público (usr, eml, pwd, c_id, card) para nomes internos.
function validateCheckout(body) {
    const { usr, eml, pwd, c_id: cid, card } = body || {};

    if (!usr || !eml || !cid || !card) throw new ValidationError('Bad Request');
    if (!isNonEmptyString(usr)) throw new ValidationError('Bad Request: usr deve ser texto');
    if (!isNonEmptyString(eml) || !EMAIL_PATTERN.test(eml)) throw new ValidationError('Bad Request: eml inválido');
    if (pwd !== undefined && pwd !== null && typeof pwd !== 'string') throw new ValidationError('Bad Request: pwd deve ser texto');

    const courseId = Number(cid);
    if (!Number.isInteger(courseId) || courseId <= 0) throw new ValidationError('Bad Request: c_id deve ser inteiro positivo');
    if (typeof card !== 'string' || !CARD_PATTERN.test(card)) throw new ValidationError('Bad Request: card deve ser texto contendo apenas dígitos');

    return { name: usr.trim(), email: eml.trim(), password: pwd || undefined, courseId, cardNumber: card };
}

module.exports = { validateCheckout };
