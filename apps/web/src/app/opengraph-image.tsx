import { ImageResponse } from 'next/og';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';

// Link-preview card shown when the site URL is pasted into chats and social apps.
export const alt = 'Pran Rekha: patient-approved emergency access to medical records';
export const size = { width: 1200, height: 630 };
export const contentType = 'image/png';

export default async function Image() {
  // The build runs from apps/web, so public/ resolves from the working directory.
  const logo = await readFile(join(process.cwd(), 'public/brand/pranrekha-logo.png'));
  const logoSrc = `data:image/png;base64,${logo.toString('base64')}`;

  return new ImageResponse(
    (
      <div
        style={{
          width: '100%',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          background: '#ffffff',
          fontFamily: 'sans-serif'
        }}
      >
        <div style={{ display: 'flex', height: 14, background: '#dc143c' }} />
        <div
          style={{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '0 80px'
          }}
        >
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={logoSrc} width={860} height={176} alt="" />
          <div style={{ display: 'flex', marginTop: 56, fontSize: 44, fontWeight: 600, color: '#0f172a', textAlign: 'center' }}>
            Your medical record, ready in an emergency
          </div>
          <div style={{ display: 'flex', marginTop: 18, fontSize: 28, color: '#475569', textAlign: 'center' }}>
            Patients choose what paramedics see. Every view is audited.
          </div>
        </div>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            padding: '0 80px 44px',
            fontSize: 24,
            color: '#64748b'
          }}
        >
          <span>pranrekha.rabidahal.com.np</span>
          <span style={{ color: '#003893', fontWeight: 600 }}>Demo · synthetic data only</span>
        </div>
      </div>
    ),
    { ...size }
  );
}
