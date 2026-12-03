// Current password validation (before CR-77)
const MIN_LENGTH = 6;

function validatePassword(password) {
  const value = (password || '').trim();
  if (value.length < MIN_LENGTH) {
    return { valid: false, message: 'A senha deve ter no mínimo 6 caracteres' };
  }
  return { valid: true };
}

module.exports = { validatePassword, MIN_LENGTH };
