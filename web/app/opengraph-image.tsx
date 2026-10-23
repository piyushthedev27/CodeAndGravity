import { ImageResponse } from 'next/og';

export const size = { width: 1200, height: 630 };
export const contentType = 'image/png';

export default function OG() {
  return new ImageResponse(
    (
      <div style={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: 80, background: '#070b1a', color: '#eef2ff' }}>
        <div style={{ fontSize: 28, letterSpacing: 8, color: '#7CFFCB', display: 'flex' }}>LOOP PHYSICS</div>
        <div style={{ fontSize: 120, fontWeight: 900, lineHeight: 1, marginTop: 20, display: 'flex' }}>CODE AND GRAVITY</div>
        <div style={{ fontSize: 36, color: '#98a2c7', marginTop: 24, display: 'flex' }}>Satisfying ball physics you can watch and play.</div>
      </div>
    ),
    size,
  );
}
