import {mount} from './avue.js'
mount({
 data:()=>({form:{name:'手冲咖啡',kind:'single',stock:8},bad:false,msg:'选择组合装后填写每箱件数'}),
 computed:{option(){return {labelPosition:'top',menuBtn:false,span:24,gutter:12,column:[
  {label:'商品名称',prop:'name',maxlength:30},{label:'销售规格',prop:'kind',type:'radio',dicData:[{label:'单件',value:'single'},{label:'组合装',value:'set'}]},
  {label:'每箱件数',prop:'pack',type:'number',min:1,precision:0,display:this.form.kind==='set'},
  {label:'可售库存',prop:'stock',type:'number',min:0,precision:0}]}}},
 methods:{save(){
  let f=this.form
  this.bad=!f.name?.trim()||!Number.isInteger(f.stock)||(f.kind==='set'&&!(f.pack>=2))
  this.msg=this.bad?'请检查商品名称和库存，组合装每箱至少 2 件':f.name+' · 合计 '+f.stock*(f.kind==='set'?f.pack:1)+' 件'
 }},
 template:`<div><header><b>百川商管</b>商品中心 / 演示</header><h1>商品规格与库存</h1>
 <div class="layout"><section class="box"><h2>库存换算</h2><small>按销售单位维护库存，组合装按每箱件数换算。</small><p id="feedback" role="status" :class="{bad}">{{msg}}</p></section>
 <section class="box"><avue-form v-model="form" :option="option"/><el-button type="primary" @click="save">核算库存</el-button></section></div></div>`
})
