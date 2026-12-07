const express = require('express');
const { asyncHandler } = require('../middlewares/asyncHandler');
const { requireAdmin } = require('../middlewares/adminAuth');

function buildRoutes({ checkoutController, reportController, userController, adminToken }) {
    const router = express.Router();
    const admin = requireAdmin(adminToken);

    router.post('/api/checkout', asyncHandler(checkoutController.checkout));
    router.get('/api/admin/financial-report', admin, asyncHandler(reportController.financialReport));
    router.delete('/api/users/:id', admin, asyncHandler(userController.remove));

    return router;
}

module.exports = { buildRoutes };
