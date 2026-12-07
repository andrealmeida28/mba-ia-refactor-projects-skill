const { run } = require('./connection');
const { PaymentStatus } = require('../models/constants');
const { hashPassword } = require('../utils/password');

async function createSchema(db) {
    await run(db, `CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT, deleted_at DATETIME)`);
    await run(db, `CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL NOT NULL, active INTEGER NOT NULL DEFAULT 1)`);
    await run(db, `CREATE TABLE IF NOT EXISTS enrollments (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
        course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT)`);
    await run(db, `CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY,
        enrollment_id INTEGER NOT NULL REFERENCES enrollments(id) ON DELETE RESTRICT,
        amount REAL NOT NULL, status TEXT NOT NULL)`);
    await run(db, 'CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');
}

// Mesmos registros de exemplo do projeto original; a senha agora é gravada com hash.
async function seed(db) {
    await run(db, 'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', ['Leonan', 'leonan@fullcycle.com.br', hashPassword('123')]);
    await run(db, 'INSERT INTO courses (title, price, active) VALUES (?, ?, 1), (?, ?, 1)', ['Clean Architecture', 997.0, 'Docker', 497.0]);
    await run(db, 'INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await run(db, 'INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, ?)', [PaymentStatus.PAID]);
}

module.exports = { createSchema, seed };
