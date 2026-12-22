const mongoose=require("/var/www/dev/node_modules/mongoose");
const uri="mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";
mongoose.connect(uri).then(async()=>{const rows=await mongoose.connection.db.listCollections().toArray();console.log("Collections:",rows.map(x=>x.name).join(", "));await mongoose.disconnect();}).catch(e=>{console.error(e.message);process.exit(1);});
