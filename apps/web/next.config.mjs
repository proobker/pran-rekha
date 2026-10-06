export default {
  transpilePackages: ['@pran-rekha/contracts'],
  allowedDevOrigins: [
    '*.trycloudflare.com',
    'measuring-posted-authentication-appliances.trycloudflare.com',
    '*.ngrok-free.dev',
    'localhost:5173'
  ],
  async redirects() {
    return [{ source: '/', destination: '/patient', permanent: false }];
  },
  async rewrites() {
    return [{ source: '/api/:path*', destination: 'http://127.0.0.1:4100/api/:path*' }];
  }
};
