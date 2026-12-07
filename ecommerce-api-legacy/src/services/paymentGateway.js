const { PaymentStatus, APPROVED_CARD_PREFIX } = require('../models/constants');
const { maskCard } = require('../utils/logger');

// Gateway simulado: mantém a regra original (prefixo do cartão define aprovação).
class FakePaymentGateway {
    constructor({ apiKey, logger }) {
        this.apiKey = apiKey;
        this.logger = logger;
    }

    charge(cardNumber, amount) {
        this.logger.info('Processando pagamento', { card: maskCard(cardNumber), amount });
        return cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PaymentStatus.PAID : PaymentStatus.DENIED;
    }
}

module.exports = FakePaymentGateway;
