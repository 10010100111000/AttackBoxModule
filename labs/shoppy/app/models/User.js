const mongoose = require('mongoose');

const userSchema = new mongoose.Schema({
  username: String,
  password: String,
  notes: String,
}, {
  collection: 'users',
  strict: false,
  versionKey: false,
  id: false,
});

module.exports = mongoose.models.User || mongoose.model('User', userSchema);
