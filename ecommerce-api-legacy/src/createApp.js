const express = require('express');
const { createDatabase } = require('./database/connection');
const { createSchema, seed } = require('./database/schema');
const UserModel = require('./models/userModel');
const CourseModel = require('./models/courseModel');
const EnrollmentModel = require('./models/enrollmentModel');
const PaymentModel = require('./models/paymentModel');
const AuditLogModel = require('./models/auditLogModel');
const FakePaymentGateway = require('./services/paymentGateway');
const CheckoutService = require('./services/checkoutService');
const ReportService = require('./services/reportService');
const UserService = require('./services/userService');
const { createCheckoutController } = require('./controllers/checkoutController');
const { createReportController } = require('./controllers/reportController');
const { createUserController } = require('./controllers/userController');
const { buildRoutes } = require('./routes');
const { createErrorHandler } = require('./middlewares/errorHandler');

// Composition root: cria a infraestrutura e injeta as dependências em cada camada.
async function createApp({ config, logger, db: injectedDb } = {}) {
    const db = injectedDb || await createDatabase(config.databasePath);
    if (!injectedDb) {
        await createSchema(db);
        await seed(db);
    }

    const users = new UserModel(db);
    const courses = new CourseModel(db);
    const enrollments = new EnrollmentModel(db);
    const payments = new PaymentModel(db);
    const auditLogs = new AuditLogModel(db);
    const paymentGateway = new FakePaymentGateway({ apiKey: config.paymentGatewayKey, logger });

    const checkoutService = new CheckoutService({ db, users, courses, enrollments, payments, auditLogs, paymentGateway, logger });
    const reportService = new ReportService({ enrollments });
    const userService = new UserService({ db, users });

    const app = express();
    app.use(express.json());
    app.use(buildRoutes({
        checkoutController: createCheckoutController({ checkoutService }),
        reportController: createReportController({ reportService }),
        userController: createUserController({ userService }),
        adminToken: config.adminApiToken,
    }));
    app.use(createErrorHandler(logger));
    return { app, db };
}

module.exports = { createApp };
