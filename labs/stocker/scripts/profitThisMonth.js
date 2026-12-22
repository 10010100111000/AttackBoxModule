const mongoose = require("/var/www/dev/node_modules/mongoose");
const uri = "mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";
const Order = mongoose.model("Order", new mongoose.Schema({
  items: [{ price: Number, amount: Number }],
  createdAt: Date
}));

mongoose.connect(uri).then(async () => {
  const start = new Date();
  start.setDate(1);
  start.setHours(0, 0, 0, 0);
  const orders = await Order.find({ createdAt: { $gte: start } });
  const total = orders.reduce((sum, order) => sum + order.items.reduce((n, item) => n + Number(item.price) * Number(item.amount), 0), 0);
  console.log("Orders this month:", orders.length);
  console.log("Gross sales:", total.toFixed(2));
  await mongoose.disconnect();
}).catch((error) => { console.error(error.message); process.exit(1); });
