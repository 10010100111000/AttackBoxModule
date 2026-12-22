const mongoose=require("/var/www/dev/node_modules/mongoose");
const uri="mongodb://dev:IHeardPassphrasesArePrettySecure@127.0.0.1:27017/dev?authSource=admin&w=1";
const User=mongoose.model("User",new mongoose.Schema({username:String,password:String}));
mongoose.connect(uri).then(async()=>{
  const users=await User.find({}, {username:1}).sort({username:1});
  console.log("Application accounts:",users.map(user=>user.username).join(", "));
  console.log("Database:",mongoose.connection.name);
  await mongoose.disconnect();
}).catch(error=>{console.error(error.message);process.exit(1);});
