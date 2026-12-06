import app from './src/app.js';

const port=Number(process.env.PORT||8080);
const host=process.env.HOST||'0.0.0.0';
app.listen(port,host,()=>process.stdout.write('Campus Orientation listening on '+host+':'+port+'\n'));
