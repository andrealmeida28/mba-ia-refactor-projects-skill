const { run } = require('../database/connection');

class AuditLogModel {
    constructor(db) { this.db = db; }

    record(action) {
        return run(this.db, "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]);
    }
}

module.exports = AuditLogModel;
