const mongoose=require("/var/www/dev/node_modules/mongoose");
const uri="mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";
const Order=mongoose.model("Order",new mongoose.Schema({items:[{price:Number,amount:Number}],createdAt:Date}));
mongoose.connect(uri).then(async()=>{const start=new Date();start.setDate(1);start.setHours(0,0,0,0);const rows=await Order.find({createdAt:{$gte:start}});const total=rows.reduce((s,o)=>s+o.items.reduce((n,i)=>n+Number(i.price)*Number(i.amount),0),0);console.log("Orders:",rows.length,"Gross sales:",total.toFixed(2));await mongoose.disconnect();}).catch(e=>{console.error(e.message);process.exit(1);});
