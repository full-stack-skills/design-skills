import {createApp,ref,computed} from 'vue/dist/vue.esm-bundler.js'
const regions={'东区':[132,115,142,109,176,202,182],'西区':[87,116,96,128,138,192,161]}
const days=['周一','周二','周三','周四','周五','周六','周日']
createApp({
  setup(){
    const region=ref('东区'), chosen=ref(5), offline=ref(false)
    const series=computed(()=>regions[region.value])
    const total=computed(()=>series.value.reduce((a,b)=>a+b,0))
    const peak=computed(()=>Math.max(...series.value))
    return {region,regions,days,chosen,series,total,peak,offline}
  },
  template:`<main class="wrap">
    <header class="row between"><span class="brand">北岸咖啡 / 运营分析</span>
      <button @click="offline=!offline">{{offline?'重新连接':'暂停同步'}}</button></header>
    <div class="row between heading"><div><h1>门店经营周报</h1><p class="meta">6 月 8 日至 14 日 · 模拟数据</p></div>
      <div class="row"><button v-for="(_,name) in regions" :key="name" :aria-pressed="region===name" @click="region=name">{{name}}</button></div>
    </div>
    <p id="feedback" role="status" :class="{stale:offline}">{{offline?'连接已暂停，保留上次同步的周报':'已同步 · 本周已结算'}}</p>
    <div class="metrics">
      <div>成交单量<strong id="total">{{total}}</strong></div>
      <div>日均单量<strong>{{(total/7).toFixed(1)}}</strong></div>
      <div>单日峰值<strong>{{peak}}</strong></div>
    </div>
    <section class="surface"><h2>每日成交趋势</h2><p class="meta">选择日期查看当天占比 · 单位为单</p>
      <div class="plot">
        <button v-for="(n,i) in series" :key="i" :aria-pressed="chosen===i" :aria-label="days[i]" @click="chosen=i">
          <span>{{n}}</span><i :style="{'--volume':n/peak*100+'%', height:n/peak*175+'px'}"></i>{{days[i]}}
        </button>
      </div>
      <div id="detail" aria-live="polite">{{region}} · {{days[chosen]}}成交 {{series[chosen]}} 单，占全周 {{(series[chosen]/total*100).toFixed(1)}}%</div>
    </section>
  </main>`
}).mount('#app')
