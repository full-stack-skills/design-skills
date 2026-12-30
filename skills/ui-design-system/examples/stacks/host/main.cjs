const {app,BrowserWindow,ipcMain}=require('electron')
const fs=require('node:fs')
const path=require('node:path')
const egg=process.argv.includes('--egg')
const output=process.env.SNAPSHOT
if(process.env.DEMO_PROFILE)app.setPath('userData',process.env.DEMO_PROFILE)
if(output){
 setTimeout(()=>app.exit(2),18000).unref()
 app.on('browser-window-created',(_,win)=>{
  const wc=win.webContents
  wc.once('did-finish-load',async()=>{
   try{
    const read=code=>wc.executeJavaScript(code)
    const click=()=>read("document.querySelector('[data-run]').click()")
    const status=()=>read("document.querySelector('#feedback').innerText")
    if(egg){
      if(await read('window.upgradeInfo.versionName')!=='2.8.1')throw Error('未收到本地版本')
      await click()
      if(!(await status()).includes('中断'))throw Error('未显示中断')
    }
    await click()
    if(!(await status()).includes(egg?'模拟下载完成':'已归档'))throw Error('状态异常')
    await new Promise(resolve=>setTimeout(resolve,350))
    fs.writeFileSync(output,(await wc.capturePage()).toPNG())
    await click()
    if(!(await status()).includes(egg?'保留当前版本':'已选'))throw Error('恢复失败')
    app.exit(0)
   }catch(error){console.error(error);app.exit(1)}
  })
 })
}
if(egg){
 const {FileUpgradeDataResponse}=require('@toolsetlink/upgradelink-api-typescript')
 const model=new FileUpgradeDataResponse({versionName:'2.8.1',versionCode:20801})
 ipcMain.on('demo-version',event=>{event.returnValue={versionName:model.versionName}})
 const {ElectronEgg}=require('ee-core')
 new ElectronEgg().run()
}else{
 app.whenReady().then(()=>{
  const win=new BrowserWindow({width:1024,height:740,webPreferences:{contextIsolation:true,sandbox:true,nodeIntegration:false}})
  win.loadFile(path.join(__dirname,'../previews/electron/index.html'))
 })
 app.on('window-all-closed',()=>app.quit())
}
