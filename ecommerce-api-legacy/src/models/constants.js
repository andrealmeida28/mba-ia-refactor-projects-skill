const PaymentStatus = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });

// Regra do gateway simulado: cartões iniciados por este prefixo são aprovados.
const APPROVED_CARD_PREFIX = '4';

const MIN_PASSWORD_LENGTH = 8;

const UNKNOWN_STUDENT = 'Unknown';

module.exports = { PaymentStatus, APPROVED_CARD_PREFIX, MIN_PASSWORD_LENGTH, UNKNOWN_STUDENT };
