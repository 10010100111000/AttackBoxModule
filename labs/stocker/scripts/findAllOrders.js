const mongoose = require("/var/www/dev/node_modules/mongoose");
const uri = "mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";
const Order = mongoose.model("Order", new mongoose.Schema({
  items: [{ title: String, price: Number, amount: Number }],
  createdAt: Date
}));

mongoose.connect(uri).then(async () => {
  const orders = await Order.find().sort({ createdAt: -1 }).limit(25);
  console.log("Production orders:", orders.length);
  orders.forEach((order) => console.log(order.id, order.items.length, order.createdAt));
  await mongoose.disconnect();
}).catch((error) => { console.error(error.message); process.exit(1); });
