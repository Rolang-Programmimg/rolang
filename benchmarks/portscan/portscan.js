// Port scanner (JavaScript/Node, net): sequential TCP connect scan.
const net = require('net');

function probe(port) {
  return new Promise((resolve) => {
    const s = net.connect({ host: '127.0.0.1', port, timeout: 200 });
    s.once('connect', () => { s.destroy(); resolve(true); });
    s.once('timeout', () => { s.destroy(); resolve(false); });
    s.once('error', () => resolve(false));
  });
}

(async () => {
  let found = 0;
  for (let port = 20000; port < 25000; port++) {
    if (await probe(port)) {
      console.log(`open ${port}`);
      found++;
    }
  }
  console.log(`open_count=${found} scanned=5000`);
})();
