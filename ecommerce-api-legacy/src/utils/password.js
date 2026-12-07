const crypto = require('crypto');

const KEY_LENGTH = 64;

function hashPassword(plain) {
    const salt = crypto.randomBytes(16).toString('hex');
    const hash = crypto.scryptSync(plain, salt, KEY_LENGTH).toString('hex');
    return `scrypt$${salt}$${hash}`;
}

function verifyPassword(plain, stored) {
    const [scheme, salt, hash] = String(stored).split('$');
    if (scheme !== 'scrypt' || !salt || !hash) return false;
    const expected = Buffer.from(hash, 'hex');
    const candidate = crypto.scryptSync(plain, salt, expected.length);
    return crypto.timingSafeEqual(candidate, expected);
}

module.exports = { hashPassword, verifyPassword };
