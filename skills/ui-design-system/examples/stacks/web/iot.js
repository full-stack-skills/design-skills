import {createApp,markRaw} from 'vue'
import {createStore} from 'vuex'
import * as echarts from 'echarts'
import './base.scss'
const store=createStore({state:{unit:0},mutations:{select(s,i){s.unit=i}}})
createApp({
 data:()=>({offline:false}),
 computed:{index(){return this.$store.state.unit},series(){return this.index?[14,12,16,15,13,17,18]:[21,24,18,26,29,25,27]}},
 mounted(){
  this.chart=markRaw(echarts.init(this.$refs.plot))
  this.ro=markRaw(new ResizeObserver(()=>this.chart.resize()))
  this.ro.observe(this.$refs.plot);this.paint()
 },
 beforeUnmount(){this.ro.disconnect();this.chart.dispose()},
 methods:{
  select(i){this.$store.commit('select',i);this.paint()},
  paint(){this.chart.setOption({animation:false,color:['#087a72'],grid:{left:34,top:16,bottom:32,right:14},tooltip:{trigger:'axis',confine:true},
   xAxis:{type:'category',data:['08','09','10','11','12','13','14']},yAxis:{type:'value',min:0,max:40},series:[{name:'温度',data:this.series,type:'line',symbolSize:9,areaStyle:{opacity:.1}}]})}
 },
 template:`<div style="--accent:#08685f;--shape:50%"><header><b>溪源物联</b>设备监控 / 演示</header>
 <h1>机房温度监测</h1><small>08:00 – 14:00　·　每小时采样</small>
 <div class="layout"><section class="box"><h2>选择探头</h2><div class="actions">
 <button class="action" :aria-pressed="index===0" @click="select(0)">A 区</button>
 <button class="action" :aria-pressed="index===1" @click="select(1)">B 区</button></div>
 <p id="feedback" :class="{bad:offline}" role="status">{{offline?'连接中断，保留上次数据':'同步正常'}} · {{index?'B':'A'}} 区</p>
 <button class="action alt" @click="offline=!offline">{{offline?'重新连接':'暂停同步'}}</button></section>
 <section class="box"><div class="spread"><div class="number">{{series[6]}} °C</div><small>峰值 {{Math.max(...series)}} °C</small></div><div class="plot" ref="plot" role="img" :aria-label="'逐小时温度 '+series.join('、')"></div></section></div></div>`
}).use(store).mount('#app')
