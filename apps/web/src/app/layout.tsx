import type { ReactNode } from 'react';
import type { Metadata, Viewport } from 'next';
import '@fontsource/noto-sans-devanagari/400.css';
import '../styles.css';
import '../platform/portal.css';
const siteDescription = 'Patients choose which signed records paramedics can see in an emergency. Time-limited, audited access. Demo with synthetic data.';
export const metadata: Metadata = {
  metadataBase: new URL('https://pranrekha.rabidahal.com.np'),
  title: 'Pran Rekha',
  description: siteDescription,
  applicationName: 'Pran Rekha',
  // Link previews in chat apps; the image comes from app/opengraph-image.tsx.
  openGraph: { type: 'website', siteName: 'Pran Rekha', title: 'Pran Rekha', description: siteDescription, url: '/' },
  twitter: { card: 'summary_large_image', title: 'Pran Rekha', description: siteDescription },
  appleWebApp: { capable: true, title: 'Pran Rekha', statusBarStyle: 'default' },
  icons: { icon: '/icons/favicon-32.png', apple: '/icons/apple-touch-icon.png' }
};
export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  themeColor: [{ media: '(prefers-color-scheme: light)', color: '#dc143c' }, { media: '(prefers-color-scheme: dark)', color: '#0f172a' }]
};
const themeScript="try{if(localStorage.getItem('pran-theme')==='dark')document.documentElement.dataset.theme='dark'}catch(e){}";
export default function RootLayout({ children }: { children: ReactNode }) {
  // Applies a remembered dark choice before first paint; light is the default.
  return <html lang="en" suppressHydrationWarning><head><script dangerouslySetInnerHTML={{__html:themeScript}}/></head><body>{children}</body></html>;
}
