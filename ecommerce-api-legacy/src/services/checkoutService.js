const { withTransaction } = require('../database/transaction');
const { PaymentStatus, MIN_PASSWORD_LENGTH } = require('../models/constants');
const { NotFoundError, ValidationError } = require('../utils/errors');
const { hashPassword } = require('../utils/password');

class CheckoutService {
    constructor({ db, users, courses, enrollments, payments, auditLogs, paymentGateway, logger }) {
        Object.assign(this, { db, users, courses, enrollments, payments, auditLogs, paymentGateway, logger });
    }

    async checkout({ name, email, password, courseId, cardNumber }) {
        const course = await this.courses.findActiveById(courseId);
        if (!course) throw new NotFoundError('Curso não encontrado');

        const existingUser = await this.users.findActiveByEmail(email);
        if (!existingUser && (!password || password.length < MIN_PASSWORD_LENGTH)) {
            throw new ValidationError(`Senha obrigatória para novo usuário (mínimo ${MIN_PASSWORD_LENGTH} caracteres)`);
        }

        // Decisão de pagamento antes de qualquer escrita.
        const status = this.paymentGateway.charge(cardNumber, course.price);
        if (status === PaymentStatus.DENIED) throw new ValidationError('Pagamento recusado');

        const result = await withTransaction(this.db, async () => {
            const userId = existingUser
                ? existingUser.id
                : await this.users.create({ name, email, passwordHash: hashPassword(password) });
            const enrollmentId = await this.enrollments.create(userId, course.id);
            await this.payments.create(enrollmentId, course.price, status);
            await this.auditLogs.record(`Checkout curso ${course.id} por ${userId}`);
            return { userId, enrollmentId };
        });

        this.logger.info('Checkout concluído', { userId: result.userId, courseId: course.id });
        return { enrollmentId: result.enrollmentId };
    }
}

module.exports = CheckoutService;
