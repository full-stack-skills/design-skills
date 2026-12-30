// 构建独立的离线入口，保留实际进入浏览器的依赖许可。
const fs = require('node:fs')
const path = require('node:path')
const esbuild = require('esbuild')
const notices = new Map()
for (const entry of ['mobile-app/main.jsx','enterprise-admin/main.jsx','dashboard/main.js']) {
  const {metafile:{outputs}} = esbuild.buildSync({
    entryPoints: [entry], bundle:true, minify:true, metafile:true, legalComments:'inline',
    outfile: path.join(path.dirname(entry),'app.js'),
    define: {'process.env.NODE_ENV':'"production"','__VUE_OPTIONS_API__':'true',
             '__VUE_PROD_DEVTOOLS__':'false','__VUE_PROD_HYDRATION_MISMATCH_DETAILS__':'false'}
  })
  for (const output of Object.values(outputs)) for (const [file, info] of Object.entries(output.inputs)) {
    if (!info.bytesInOutput) continue
    if (!file.startsWith('node_modules/')) continue
    let folder = path.dirname(file)
    while (folder !== '.' && !fs.existsSync(path.join(folder,'package.json'))) folder = path.dirname(folder)
    while (folder !== '.' && !JSON.parse(fs.readFileSync(path.join(folder,'package.json'))).name) {
      folder = path.dirname(folder)
      while (folder !== '.' && !fs.existsSync(path.join(folder,'package.json'))) folder = path.dirname(folder)
    }
    if(folder==='.') throw new Error(file)
    const pkg = JSON.parse(fs.readFileSync(path.join(folder,'package.json')))
    const key = pkg.name+'@'+pkg.version
    if(notices.has(key)) continue
    // icons-svg 的 npm 包没有单独附 LICENSE，使用同一上游仓库的 icons 许可。
    if(pkg.name==="@ant-design/icons-svg") folder="node_modules/@ant-design/icons"
    const license = fs.readdirSync(folder).find(f=>/^licen[sc]e(\.(md|txt))?$/i.test(f))
    if(!license) throw new Error('missing license: '+folder)
    notices.set(key,fs.readFileSync(path.join(folder,license),'utf8').trim().split('\n').map(line=>line.trimEnd()).join('\n'))
  }
}
fs.writeFileSync('THIRD-PARTY.txt',[...notices.keys()].sort().map(k=>k+'\n'+notices.get(k)).join('\n\n')+'\n')
