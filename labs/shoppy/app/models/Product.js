const mongoose = require('mongoose');

const productSchema = new mongoose.Schema({
  name: String,
  price: Number,
}, {
  collection: 'products',
  strict: false,
  versionKey: false,
  id: false,
});

module.exports = mongoose.models.Product || mongoose.model('Product', productSchema);
