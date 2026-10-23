// Copies the simulation engine into public/sim so the site serves it. Single source of truth stays in ../engine, ../specs.
import { cpSync, rmSync, mkdirSync } from 'node:fs';
const root = new URL('../../', import.meta.url), out = new URL('../public/sim/', import.meta.url);
rmSync(out, { recursive: true, force: true }); mkdirSync(out, { recursive: true });
for (const p of ['engine', 'specs', 'embed.html']) cpSync(new URL(p, root), new URL(p, out), { recursive: true });
console.log('engine synced -> public/sim');
