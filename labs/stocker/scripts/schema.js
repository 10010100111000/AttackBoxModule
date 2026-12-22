const mongoose = require("/var/www/dev/node_modules/mongoose");
const uri = "mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";

mongoose.connect(uri).then(async () => {
  const collections = await mongoose.connection.db.listCollections().toArray();
  console.log("Database collections:");
  collections.forEach((collection) => console.log(collection.name));
  await mongoose.disconnect();
}).catch((error) => { console.error(error.message); process.exit(1); });
