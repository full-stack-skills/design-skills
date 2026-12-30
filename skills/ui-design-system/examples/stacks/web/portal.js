import {createApp} from 'vue'
import {createPinia,defineStore} from 'pinia'
import {BButton,BFormInput,BFormCheckbox} from 'bootstrap-vue-next'
import 'bootstrap/dist/css/bootstrap.css'
import 'bootstrap-vue-next/dist/bootstrap-vue-next.css'
import './base.scss'
const useOrg=defineStore('org',{state:()=>({name:'微澜科技',weekly:true,saved:'微澜科技',subscribed:true})})
createApp({
 components:{BButton,BFormInput,BFormCheckbox},
 setup(){return {org:useOrg()}},
 data:()=>({panel:0,msg:'修改后点击保存',bad:false}),
 methods:{
  save(){
   this.bad=!this.org.name.trim()
   if(this.bad){this.msg='企业简称不能为空';this.panel=0;return}
   this.org.saved=this.org.name.trim()
   this.org.subscribed=this.org.weekly
   this.msg=this.org.saved+' 已保存'
  }
 },
 template:`<div style="--accent:#64449b"><header><b>微澜协作</b>企业门户 / 演示</header><h1>企业偏好设置</h1>
 <small>已保存　{{org.saved}} · 周报{{org.subscribed?'开启':'关闭'}}</small>
 <div class="layout"><nav class="box actions"><b-button v-for="(name,i) in ['企业资料','通知偏好']" :variant="panel===i?'primary':'outline-secondary'" @click="panel=i">{{name}}</b-button></nav>
 <section class="box"><div v-if="!panel"><h2>企业资料</h2><label for="org" class="form-label">企业简称</label><b-form-input id="org" v-model="org.name" maxlength="24" :state="bad?false:null"/></div>
 <div v-else><h2>通知偏好</h2><b-form-checkbox v-model="org.weekly" switch>接收经营周报</b-form-checkbox></div>
 <p role="status" id="feedback" :class="{bad}">{{msg}}</p><b-button variant="primary" @click="save">保存设置</b-button></section></div></div>`
}).use(createPinia()).mount('#app')
