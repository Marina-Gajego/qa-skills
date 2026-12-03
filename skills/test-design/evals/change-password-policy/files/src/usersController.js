const { validatePassword } = require('./passwordValidator');
const db = require('./db');
const bcrypt = require('bcrypt');

async function createUser(req, res) {
  const { name, email, password } = req.body;
  const check = validatePassword(password);
  if (!check.valid) return res.status(400).json({ message: check.message });
  const exists = await db.users.findByEmail(email);
  if (exists) return res.status(409).json({ message: 'E-mail já cadastrado' });
  const hash = await bcrypt.hash(password, 10);
  const user = await db.users.insert({ name, email, password_hash: hash });
  return res.status(201).json({ id: user.id, name, email });
}

async function changePassword(req, res) {
  const { currentPassword, newPassword } = req.body;
  const user = await db.users.findById(req.user.id);
  const ok = await bcrypt.compare(currentPassword, user.password_hash);
  if (!ok) return res.status(401).json({ message: 'Senha atual incorreta' });
  const check = validatePassword(newPassword);
  if (!check.valid) return res.status(400).json({ message: check.message });
  await db.users.update(user.id, { password_hash: await bcrypt.hash(newPassword, 10) });
  return res.status(204).send();
}

module.exports = { createUser, changePassword };
