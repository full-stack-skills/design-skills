import {build} from 'vite'
import {mkdir, writeFile} from 'node:fs/promises'
import {resolve} from 'node:path'
const cases={layui:'角色权限',tenant:'租户工作台',portal:'企业设置',merchant:'商户管理',sku:'商品规格',iot:'设备监测',sales:'经营分析',electron:'资料归档',tauri:'文件处理',upgrade:'应用更新'}
for(const [name,title] of Object.entries(cases)){
 if(process.argv.length>2&&!process.argv.slice(2).includes(name))continue
 const out=resolve('../previews',name)
 await mkdir(out,{recursive:true})
 const entry=['electron','tauri','upgrade'].includes(name)?'desktop.js':name==='tenant'||name==='sales'?name+'.jsx':name+'.js'
 await build({
  configFile:false,base:'./',logLevel:'error',
  resolve:{alias:[{find:/^vue$/,replacement:resolve('node_modules/vue/dist/vue.esm-bundler.js')}]},
  define:{'process.env.NODE_ENV':'"production"',__DEMO__:JSON.stringify(name)},
  build:{outDir:out,emptyOutDir:false,lib:{entry:resolve(entry),formats:['iife'],name:'BusinessDemo',fileName:()=> 'app.js',cssFileName:'app'},
    rollupOptions:{output:{inlineDynamicImports:true}}}
 })
 await writeFile(resolve(out,'index.html'),'<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><link rel="stylesheet" href="./app.css"><body><main id="app"></main><script src="./app.js"></script></body></html>\n')
 console.log('built',name)
}
