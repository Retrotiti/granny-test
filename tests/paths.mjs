// Where things live: pictures and temporary files go in work/, which git ignores.
import fs from 'fs'; import { fileURLToPath } from 'url';
export const ROOT = fileURLToPath(new URL('..', import.meta.url)), WORK = (process.env.MAMIE_WORK || ROOT + 'work').replace(/\/$/, '') + '/'; fs.mkdirSync(WORK, { recursive: true });
