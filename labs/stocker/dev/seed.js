const mongoose = require("mongoose");
const dbURI = "mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";

const User = mongoose.model("User", new mongoose.Schema({
  username: String,
  password: String
}));

const Product = mongoose.model("Product", new mongoose.Schema({
  title: String,
  description: String,
  image: String,
  price: Number,
  currentStock: Number
}));

async function seed() {
  await mongoose.connect(dbURI);

  await User.updateOne(
    { username: "admin" },
    { $setOnInsert: { username: "admin", password: "StockerAdmin2023!" } },
    { upsert: true }
  );

  const products = [
    { title: "Axe", description: "A solid oak chopping axe.", image: "axe.svg", price: 12, currentStock: 21 },
    { title: "Red Cup", description: "A hand-finished ceramic cup.", image: "red-cup.svg", price: 32, currentStock: 4 },
    { title: "Wooden Chair", description: "A compact chair in natural ash.", image: "chair.svg", price: 85, currentStock: 12 },
    { title: "Desk Lamp", description: "A warm brass lamp for the home.", image: "lamp.svg", price: 46, currentStock: 8 }
  ];

  for (const product of products) {
    await Product.updateOne(
      { title: product.title },
      { $setOnInsert: product },
      { upsert: true }
    );
  }

  await mongoose.disconnect();
}

seed().catch((error) => {
  console.error(error);
  process.exit(1);
});
