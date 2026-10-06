import type { ReactNode } from 'react';
import type { Metadata, Viewport } from 'next';
import '@fontsource/noto-sans-devanagari/400.css';
import '@fontsource/noto-sans-devanagari/500.css';
import '@fontsource/noto-sans-devanagari/600.css';
import '@fontsource/noto-sans-devanagari/700.css';
import '@fontsource/noto-sans-devanagari/800.css';
import '../styles.css';
import '../platform/portal.css';

export const metadata: Metadata = {
  title: 'Pran Rekha',
  description: 'Synthetic patient record and emergency access demonstration',
  applicationName: 'Pran Rekha',
  appleWebApp: { capable: true, title: 'Pran Rekha', statusBarStyle: 'default' },
  icons: { icon: '/icons/favicon-32.png', apple: '/icons/apple-touch-icon.png' }
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  themeColor: [{ media: '(prefers-color-scheme: light)', color: '#dc143c' }, { media: '(prefers-color-scheme: dark)', color: '#0f172a' }]
};

const themeScript = `try{var t=localStorage.getItem('pran-theme');if(!t&&window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches)t='dark';if(t==='dark')document.documentElement.dataset.theme='dark';else if(t==='light')document.documentElement.dataset.theme='light';var l=localStorage.getItem('pran-language');if(l==='ne')document.documentElement.lang='ne';else if(l==='en')document.documentElement.lang='en';}catch(e){}`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link
          href="https://fonts.googleapis.com/css2?family=Mukta:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
