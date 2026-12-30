import { compilePack } from '@foundryvtt/foundryvtt-cli'
import fs from 'node:fs'
fs.rmSync('packs/letras-miudas', { recursive: true, force: true })
await compilePack('src/pack', 'packs/letras-miudas', { log: true })
