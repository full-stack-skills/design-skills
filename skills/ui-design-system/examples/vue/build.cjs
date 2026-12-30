// 在隔离副本内运行。仅写入新目录，保留源文件与依赖锁。
const fs=require('node:fs'),path=require('node:path')
const {createRequire}=require('node:module')
const dest=path.resolve(process.argv[2]||'preview')
const cli=fs.realpathSync(process.argv[3])
const runtime=process.argv[4] || process.execPath
const compiler=path.join(cli,'bin/uniapp-cli.js')
if(!fs.existsSync(compiler))throw Error('需要 HBuilderX 的 Vue 2 uniapp-cli 目录')
fs.mkdirSync(dest)
const notices=new Map()
function include(dir) {
  let pkg
  while(dir!==path.dirname(dir)){
    const manifest=path.join(dir,'package.json')
    if(fs.existsSync(manifest)){
      pkg=JSON.parse(fs.readFileSync(manifest))
      if(pkg.name)break
    }
    dir=path.dirname(dir)
  }
  if(!pkg?.name) throw Error(dir)
  const key=pkg.name+'@'+pkg.version
  if(notices.has(key))return
  if(['@ant-design/icons-svg','@ant-design/icons-vue'].includes(pkg.name)) {
    notices.set(key,fs.readFileSync(path.join(__dirname,'icons-license.txt'),'utf8').trim())
    return
  }
  const file=fs.readdirSync(dir).find(f=>/^licen[sc]e(\.(md|txt))?$/i.test(f))
  if(!file)throw Error('missing license '+key)
  notices.set(key,fs.readFileSync(path.join(dir,file),'utf8').trim().split('\n').map(l=>l.trimEnd()).join('\n'))
}
async function build() {
  for (const [key,title] of Object.entries({'element-ui':'盘点复核','element-plus':'维修派单','ant-vue':'报销审批',vant:'面包自提'})){
    const dir=path.join(__dirname,key==='element-ui'?'legacy':'modern')
    const req=createRequire(path.join(dir,'package.json'))
    const target=path.join(dest,key)
    const vue=req.resolve(key==='element-ui'?'vue/dist/vue.esm.js':'vue/dist/vue.esm-bundler.js')
    const result=await req('esbuild').build({
      absWorkingDir:dir,entryPoints:[key+'.js'],bundle:true,minify:true,metafile:true,
      outfile:path.join(target,'app.js'),legalComments:'inline',
      loader:{'.woff':'dataurl','.ttf':'dataurl','.woff2':'dataurl'},
      plugins:[{name:'vue-compiler',setup(b){b.onResolve({filter:/^vue$/},()=>({path:vue}))}}],
      define:{'process.env.NODE_ENV':'"production"',__VUE_OPTIONS_API__:'true',__VUE_PROD_DEVTOOLS__:'false',__VUE_PROD_HYDRATION_MISMATCH_DETAILS__:'false'}
    })
    for(const output of Object.values(result.metafile.outputs))for(const [file,info] of Object.entries(output.inputs)){
      if(info.bytesInOutput && file.startsWith('node_modules/'))include(path.dirname(path.join(dir,file)))
    }
    fs.writeFileSync(path.join(target,'index.html'),'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><link rel="stylesheet" href="app.css"><body><div id="app"></div><script src="app.js"></script></body></html>\n')
  }
  include(path.join(__dirname,'uni/node_modules/uview-ui'))
  const h5=path.join(dest,'uview')
  // Vue 2 编译器按绝对路径识别 main.js。链接路径可能导致构建成功却没有 uni 全局对象。
  require('node:child_process').execFileSync(runtime,[compiler],{
    cwd:cli,stdio:'inherit',
    env:{...process.env,UNI_INPUT_DIR:fs.realpathSync(path.join(__dirname,'uni')),
         UNI_OUTPUT_DIR:h5,UNI_PLATFORM:'h5',NODE_ENV:'production',UNI_MINIMIZE:'true'}
  })
  if(!fs.existsSync(path.join(h5,'index.html')))throw Error('没有生成 H5 入口')
  include(path.join(cli,'node_modules/@dcloudio/uni-h5'))
  fs.writeFileSync(path.join(dest,'THIRD-PARTY.txt'),[...notices.keys()].sort().map(k=>k+'\n'+notices.get(k)).join('\n\n')+'\n')
}
build().catch(e=>{console.error(e);process.exitCode=1})
