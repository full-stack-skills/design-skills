const path=require('node:path')
module.exports=()=>({
 singleLock:false,
 windowsOption:{show:true,title:'版本更新',webPreferences:{
    sandbox:true,contextIsolation:true,nodeIntegration:false,
    preload:path.resolve(__dirname,'../../../preload.cjs')
 }},
 mainServer:{protocol:'file://',indexPath:'../previews/upgrade/index.html'}
})
