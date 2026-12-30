import {createApp} from 'vue'
import {LayButton,LayTag,LaySwitch} from '@layui/layui-vue'
import '@layui/layui-vue/lib/index.css'
import './base.scss'
createApp({
 components:{LayButton,LayTag,LaySwitch},
 data:()=>({roles:['门店主管','仓库专员'],role:0,rights:[[true,true,false],[true,false,false]],msg:'选择角色后修改权限',bad:false}),
 computed:{flags(){return this.rights[this.role]}},
 methods:{
  save(){this.bad=!this.flags[0]&&this.flags[1];this.msg=this.bad?'处理退款前必须拥有订单查看权限':this.roles[this.role]+'已保存 '+this.flags.filter(Boolean).length+' 项权限'}
 },
 template:`<div style="--accent:#047b6c;--shape:50% 50% 5px 5px">
 <header><b>森禾零售</b>组织与权限 / 演示</header><h1>角色权限</h1><small>本地角色草稿　·　切换角色保留当前设置</small>
 <div class="layout"><section class="box"><h2>业务角色</h2><div class="entry spread" v-for="(r,i) in roles"><lay-button :type="role===i?'normal':'primary'" @click="role=i;bad=false;msg='已切换到'+r">{{r}}</lay-button><small>{{rights[i].filter(Boolean).length}} 项</small></div></section>
 <section class="box"><h2>{{roles[role]}}　<lay-tag>权限范围</lay-tag></h2>
 <div class="spread entry" v-for="(r,i) in ['查看订单','处理退款','导出报表']"><span>{{r}}</span><lay-switch :key="role+'-'+i" v-model="flags[i]" :onswitch-value="true" :aria-label="r"/></div>
 <p id="feedback" role="status" :class="{bad}">{{msg}}</p><lay-button type="normal" @click="save">保存权限</lay-button></section></div></div>`
}).mount('#app')
