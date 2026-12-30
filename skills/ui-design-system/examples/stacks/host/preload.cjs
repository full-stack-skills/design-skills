const {contextBridge,ipcRenderer}=require('electron')
contextBridge.exposeInMainWorld('upgradeInfo',ipcRenderer.sendSync('demo-version'))
