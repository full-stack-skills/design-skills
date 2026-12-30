import {createApp} from 'vue'
import './base.scss'
const demo=__DEMO__
const update=demo==='upgrade'
const version=window.upgradeInfo?.versionName||'2.8.1'
const view={
 electron:['松果文档','资料归档','待整理','归档预览',['合同扫描件.pdf','客户回访.xlsx','门店照片.jpg'],'归档所选','已归档'],
 tauri:['云帆工具','批量文件处理','处理队列','导出清单',['春季上新.png','新品详情.png','产品封面.png'],'生成清单','清单已生成'],
 upgrade:['溪谷客户端','版本更新','更新内容','可用版本',['修复导出时的进度显示','改善窗口缩放体验'],'模拟下载','模拟下载完成']
}[demo]
createApp({
 data:()=>({view,update,version,items:view[4],selected:view[4].slice(0,2),step:0}),
 computed:{
  bad(){return this.step===1},
  done(){return this.step===2},
  status(){
   if(this.bad)return update?'模拟网络中断，原版本仍可用':'请至少选择一份文件'
   if(this.done)return view[6]+(update?' · 未安装':' · '+this.selected.length+' 份')
   return update?'演示模式 · 保留当前版本':'已选 '+this.selected.length+' / '+this.items.length+' 份'
  }
 },
 methods:{run(){this.step=this.done?0:(update?!this.bad:!this.selected.length)?1:2}},
 template:`<div style="--accent:#315694"><header><b>{{view[0]}}</b>桌面工具 / 本地演示</header>
 <h1>{{view[1]}}</h1><small>{{update?'离线响应样例，不连接更新服务。':'使用样例文件，仅在内存中演示，不读写磁盘。'}}</small>
 <div class="layout equal"><section class="box"><h2>{{view[2]}}</h2>
 <label v-for="file in items" :key="file" class="entry actions">
 <input v-if="!update" type="checkbox" :disabled="done" :value="file" v-model="selected" @change="step=0">
 <span v-else aria-hidden="true">✓</span>{{file}}</label></section>
 <section class="box"><h2>{{view[3]}}</h2>
 <div v-if="update"><div class="number">v{{version}}</div><small>当前版本 v2.7.0　·　稳定版</small></div>
 <div v-else><small>{{selected.join('、')||'尚未选择文件'}}</small></div>
 <p id="feedback" role="status" :class="{bad}">{{status}}</p>
 <button data-run class="action" @click="run">{{done?(update?'返回':'撤销'):bad&&update?'重试':view[5]}}</button>
 </section></div></div>`
}).mount('#app')
