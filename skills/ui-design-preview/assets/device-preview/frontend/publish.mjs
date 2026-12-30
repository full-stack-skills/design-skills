// 仅回收旧清单中可校验、且新入口不再使用的主包，保留历史验收记录。
import {createHash} from 'node:crypto';
import {copyFile,lstat,readFile,readdir,unlink,writeFile} from 'node:fs/promises';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const dist = resolve(process.argv[2] || join(root,'frontend/dist'));
const manifest = join(root,'SHA256SUMS');
const digest = async path => createHash('sha256').update(await readFile(path)).digest('hex');
const old = new Map();
for (const line of (await readFile(manifest,'utf8')).trimEnd().split('\n')) {
  const [hash, path] = line.split('  ');
  if (!path || path.includes('..') || /[\\:]/.test(path) || path.startsWith('/')) throw Error(line);
  old.set(path,hash);
}
const files = ['index.html','review.html'];
const refs = new Set();
for (const file of files) {
  const html = await readFile(join(dist,file),'utf8');
  for (const ref of html.match(/assets\/main-[\w-]+\.(?:css|js)/g) || []) refs.add(ref);
}
for (const base of [root,dist]) {
  if (!(await lstat(join(base,'assets'))).isDirectory()) throw Error('Invalid assets directory');
}
const bundle = /^assets\/main-[\w-]+\.(js|css)$/;
for (const name of await readdir(join(dist,'assets'))) {
  const path = 'assets/' + name;
  if (bundle.test(path) && !refs.has(path)) throw Error('Unused build file: ' + path);
  files.push(path);
}
if (!refs.size || [...refs].some(x=>!files.includes(x))) throw Error('Incomplete preview build');
const stale = [...old.keys()].filter(x=>bundle.test(x) && !files.includes(x));
for (const path of [...files,...stale]) {
  if (files.includes(path) && !(await lstat(join(dist,path))).isFile()) throw Error(path);
  const target = join(root,path);
  const stat = await lstat(target).catch(e=>{if(e.code!=='ENOENT') throw e;});
  if (stat && (!stat.isFile() || await digest(target)!==old.get(path))) throw Error('Local change: '+path);
}
for (const file of files) await copyFile(join(dist,file),join(root,file));
for (const file of stale) await unlink(join(root,file));
const paths = [...new Set([...old.keys(),...files])].filter(x=>!stale.includes(x)).sort();
const lines = await Promise.all(paths.map(async path=>await digest(join(root,path))+'  '+path+'\n'));
await writeFile(manifest,lines.join(''));
console.log('Published preview. Removed obsolete bundles:',stale.length);
