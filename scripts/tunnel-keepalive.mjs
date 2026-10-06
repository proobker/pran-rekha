import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import QRCode from 'qrcode';

const qrPath = 'C:\\Users\\joshi\\.gemini\\antigravity-ide\\brain\\25ac9372-5ae9-4b37-8b55-05af1265ac56\\app_cloudflare_qr.png';
const urlFile = 'C:\\Users\\joshi\\.gemini\\antigravity-ide\\scratch\\current_web_tunnel.txt';

function runTunnel() {
  console.log('[tunnel-keepalive] Launching cloudflared tunnel for port 5173...');
  const proc = spawn('cloudflared', ['tunnel', '--url', 'http://localhost:5173'], {
    shell: true,
    stdio: ['ignore', 'pipe', 'pipe']
  });

  let urlFound = false;

  const handleOutput = (data) => {
    const text = data.toString();
    const match = text.match(/https:\/\/[a-z0-9-]+\.trycloudflare\.com/);
    if (match && !urlFound) {
      urlFound = true;
      const url = match[0];
      const patientUrl = `${url}/patient`;
      console.log(`\n======================================================`);
      console.log(`[tunnel-keepalive] NEW ACTIVE TUNNEL: ${patientUrl}`);
      console.log(`======================================================\n`);
      try {
        writeFileSync(urlFile, patientUrl, 'utf8');
        QRCode.toFile(qrPath, patientUrl, { width: 400, margin: 2 }).catch(() => {});
      } catch (err) {
        console.error('Failed to write QR/url file:', err);
      }
    }
  };

  proc.stdout.on('data', handleOutput);
  proc.stderr.on('data', handleOutput);

  proc.on('exit', (code, signal) => {
    console.log(`[tunnel-keepalive] cloudflared exited (code: ${code}, signal: ${signal}). Re-opening tunnel in 3s...`);
    setTimeout(runTunnel, 3000);
  });
}

runTunnel();
