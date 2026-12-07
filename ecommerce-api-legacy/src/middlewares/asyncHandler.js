// Express 4 não encaminha rejeições de handlers async: envia-as para next(err).
const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

module.exports = { asyncHandler };
