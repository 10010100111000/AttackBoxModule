const express = require("express");
const mongoose = require("mongoose");
const session = require("express-session");
const MongoStore = require("connect-mongo");
const path = require("path");
const { randomBytes } = require("crypto");
const { generatePDF } = require("./pdf");

const app = express();
const port = 3000;
const dbURI = "mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";

mongoose.set("strictQuery", false);

const UserSchema = new mongoose.Schema({
  username: String,
  password: String
});

const ProductSchema = new mongoose.Schema({
  title: String,
  description: String,
  image: String,
  price: Number,
  currentStock: Number
});

const OrderSchema = new mongoose.Schema({
  user: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
  items: [{
    title: String,
    description: String,
    image: String,
    price: Number,
    amount: Number
  }],
  createdAt: { type: Date, default: Date.now }
});

const User = mongoose.model("User", UserSchema);
const Product = mongoose.model("Product", ProductSchema);
const Order = mongoose.model("Order", OrderSchema);

app.use(express.json({ limit: "2mb" }));
app.use(express.urlencoded({ extended: false }));
app.use("/static", express.static(path.join(__dirname, "assets")));

app.use(session({
  secret: randomBytes(32).toString("hex"),
  resave: false,
  saveUninitialized: true,
  store: MongoStore.create({
    mongoUrl: dbURI,
    collectionName: "sessions"
  }),
  cookie: {
    httpOnly: true,
    sameSite: "lax"
  }
}));

function requireSession(req, res, next) {
  if (!req.session.user) {
    return res.redirect("/login?error=auth-required");
  }
  return next();
}

app.get("/health", (req, res) => {
  res.status(200).json({ status: "ok" });
});

app.get("/", (req, res) => res.redirect("/login"));

app.get("/login", (req, res) => {
  if (req.session.user) return res.redirect("/stock");
  return res.sendFile(path.join(__dirname, "templates", "login.html"));
});

app.post("/login", async (req, res) => {
  try {
    const { username, password } = req.body;
    if (!username || !password) {
      return res.redirect("/login?error=login-error");
    }

    // The original query passes request values directly to MongoDB.
    const user = await User.findOne({ username, password });
    if (!user) {
      return res.redirect("/login?error=login-error");
    }

    req.session.user = user.id;
    return res.redirect("/stock");
  } catch (error) {
    return res.status(502).send("Bad Gateway");
  }
});

app.get("/stock", requireSession, (req, res) => {
  return res.sendFile(path.join(__dirname, "templates", "stock.html"));
});

app.get("/api/products", async (req, res) => {
  if (!req.session.user) return res.json([]);
  const products = await Product.find();
  return res.json(products);
});

app.post("/api/order", requireSession, async (req, res) => {
  try {
    if (!req.body.basket || !Array.isArray(req.body.basket)) {
      return res.json({ success: false });
    }

    const items = req.body.basket.map((item) => ({
      title: item.title,
      description: item.description,
      image: item.image,
      price: item.price,
      amount: item.amount
    }));

    const order = await Order.create({
      user: req.session.user,
      items
    });

    return res.json({
      success: true,
      orderId: order.id,
      url: "/api/po/" + order.id
    });
  } catch (error) {
    return res.status(500).json({ success: false });
  }
});

app.get("/api/po/:id", requireSession, async (req, res) => {
  try {
    const order = await Order.findOne({
      _id: req.params.id,
      user: req.session.user
    });

    if (!order) return res.sendStatus(404);

    const pdf = await generatePDF(order);
    res.setHeader("Content-Type", "application/pdf");
    res.setHeader("Content-Disposition", "inline; filename=purchase-order.pdf");
    return res.send(pdf);
  } catch (error) {
    return res.status(500).send("Unable to generate purchase order");
  }
});

app.get("/logout", (req, res) => {
  req.session.destroy(() => res.redirect("/login"));
});

mongoose.connect(dbURI).then(() => {
  app.listen(port, "127.0.0.1", () => {
    console.log("Stocker development application listening on 127.0.0.1:" + port);
  });
}).catch((error) => {
  console.error("MongoDB connection failed:", error.message);
  process.exit(1);
});
