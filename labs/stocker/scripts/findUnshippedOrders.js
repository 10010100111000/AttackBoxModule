const mongoose = require("/var/www/dev/node_modules/mongoose");
const uri = "mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";
const Order = mongoose.model("Order", new mongoose.Schema({
  shipped: Boolean,
  items: [{ title: String, price: Number, amount: Number }],
  createdAt: Date
}));

mongoose.connect(uri).then(async () => {
  const orders = await Order.find({ shipped: { $ne: true } }).sort({ createdAt: 1 });
  console.log("Orders awaiting dispatch:", orders.length);
  orders.forEach((order) => console.log(order.id, order.items.length));
  await mongoose.disconnect();
}).catch((error) => { console.error(error.message); process.exit(1); });
