import {mount} from './avue.js'
mount({
 data:()=>({q:'',stores:[{name:'森禾生活',area:'北区',level:'旗舰'},{name:'江湾书店',area:'南区',level:'标准'},{name:'森禾花坊',area:'东区',level:'标准'}],
 option:{menu:false,header:false,addBtn:false,refreshBtn:false,columnBtn:false,gridBtn:false,searchShow:false,border:false,
 column:[{label:'商户',prop:'name',minWidth:96},{label:'区域',prop:'area',minWidth:64},{label:'等级',prop:'level',minWidth:64}]}}),
 computed:{matches(){return this.stores.filter(s=>[s.name,s.area,s.level].some(v=>v.includes(this.q.trim()))) }},
 template:`<div><header><b>百川商管</b>商户中心 / 演示</header><h1>签约商户</h1><small>按名称、区域或等级快速检索</small>
 <section class="box query"><div class="actions"><el-input v-model="q" aria-label="筛选商户" placeholder="名称、区域或等级" clearable/><el-button @click="q=''">重置</el-button></div>
 <p id="feedback" role="status" :class="{bad:!matches.length}">{{matches.length?'当前显示 '+matches.length+' 家商户':'没有匹配，请重置筛选'}}</p>
 <avue-crud :data="matches" :option="option"/></section></div>`
})
