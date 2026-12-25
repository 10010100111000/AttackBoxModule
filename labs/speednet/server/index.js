import { createApp } from './app.js';

const port = Number(process.env.SPEEDNET_PORT || 8080);
const runtime = await createApp();
const server = runtime.app.listen(port, '127.0.0.1', () => {
  process.stdout.write('SpeedNet listening on port ' + port + '\n');
});

let closing = false;
async function shutdown() {
  if (closing) return;
  closing = true;
  server.close(async () => {
    await runtime.close();
    process.exit(0);
  });
  setTimeout(() => process.exit(1), 10000).unref();
}

process.once('SIGINT', shutdown);
process.once('SIGTERM', shutdown);
