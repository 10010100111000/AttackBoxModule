const mongoose=require("/var/www/dev/node_modules/mongoose");
const uri="mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";
const Order=mongoose.model("Order",new mongoose.Schema({shipped:Boolean,items:[{title:String}],createdAt:Date}));
mongoose.connect(uri).then(async()=>{const rows=await Order.find({shipped:{$ne:true}}).sort({createdAt:1});console.log("Awaiting dispatch:",rows.length);rows.forEach(x=>console.log(x.id,x.items.length));await mongoose.disconnect();}).catch(e=>{console.error(e.message);process.exit(1);});
