const mongoose = require("/var/www/dev/node_modules/mongoose");
const uri = "mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";

mongoose.connect(uri).then(async () => {
  const admin = await mongoose.connection.db.admin().listDatabases();
  console.log("Database service account:", "dev");
  console.log("Accessible databases:", admin.databases.map((database) => database.name).join(", "));
  await mongoose.disconnect();
}).catch((error) => { console.error(error.message); process.exit(1); });
