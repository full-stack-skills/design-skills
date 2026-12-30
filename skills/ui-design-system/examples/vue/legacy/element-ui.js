import Vue from 'vue'
import Button from 'element-ui/lib/button'
import Input from 'element-ui/lib/input'
import InputNumber from 'element-ui/lib/input-number'
import {version} from 'element-ui/package.json'
import 'element-ui/lib/theme-chalk/base.css'
import 'element-ui/lib/theme-chalk/button.css'
import 'element-ui/lib/theme-chalk/input.css'
import 'element-ui/lib/theme-chalk/input-number.css'
import '../layout.css'
import './stock.css'

new Vue({
  el:'#app',components:{ElButton:Button,ElInput:Input,ElInputNumber:InputNumber},
  data:()=>({runtime:Vue.version+'/'+version,qty:48,note:'',error:'',done:false}),
  computed:{delta(){return this.qty===48?'账实相符':this.qty==null?'待清点':(this.qty<48?'少 ':'多 ')+Math.abs(this.qty-48)+' 件'}},
  methods:{
    save(){
      if(!Number.isInteger(this.qty))this.error='请填写实盘数量'
      else if(this.qty!==48&&!this.note.trim())this.error='请填写差异原因'
      else{this.error='';this.done=true}
    },
    reset(){this.qty=48;this.note='';this.done=false}
  },
  template:`<main id="runtime" :data-version="runtime">
    <header><b>格物仓储</b> 北仓 / 循环盘点</header>
    <h1>盘点复核</h1><p class="muted">盘点单 PD-0618　·　文具区 A-12</p>
    <div class="columns">
      <section class="panel">
        <div class="line"><h2>待盘商品</h2><small>第 3 项 / 共 8 项</small></div>
        <div class="track"><div></div></div>
        <div class="item"><div class="book" aria-hidden="true"></div><div><b>方格笔记本</b><p class="muted">B5 / 雾蓝 / 80 页</p></div></div>
        <div class="line detail"><span>商品编码</span><b>NB-2408</b></div>
        <div class="line detail"><span>库位</span><b>A-12-06</b></div>
        <div class="line detail"><span>账面数量</span><b>48 件</b></div>
      </section>
      <section class="panel">
        <h2>记录实盘</h2>
        <div class="line"><label for="actual" class="label">实盘数量（件）</label><b class="difference">{{delta}}</b></div>
        <el-input-number id="actual" v-model="qty" :precision="0" :min="0" :max="999" :disabled="done" @change="error=''"/>
        <label for="note" class="label">差异原因</label>
        <el-input id="note" type="textarea" v-model="note" :rows="2" :disabled="done" placeholder="数量不一致时必填" @input="error=''"/>
        <p id="result" role="status" :class="{error:error,success:done}">{{error||(done?'已记录 · 实盘 '+qty+' 件，'+delta:'本地演示，不会变更实际库存')}}</p>
        <el-button v-if="!done" type="primary" @click="save">提交盘点</el-button>
        <el-button v-else @click="reset">重新演示</el-button>
      </section>
    </div></main>`
})
