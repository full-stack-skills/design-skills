<template>
 <view class="sheet">
  <view class="brand">澄海能源　 /　配电监测</view>
  <view class="line"><view class="title">设备用电趋势</view><button size="mini" @click="switchUnit">切换设备</button></view>
  <view class="card">
   <view class="muted">{{unit}} 机组　·　累计用电量</view>
   <view class="num">{{total}} <text class="muted">kWh</text></view>
   <view class="plot"><l-echart ref="plot" @finished="start"/></view>
   <view class="note" id="feedback">{{message}}</view>
  </view>
  <view class="muted">本地样本　·　每两小时统计一次</view>
 </view>
</template>
<script setup>
import {ref,computed,onBeforeUnmount} from 'vue'
import {onResize} from '@dcloudio/uni-app'
import LEchart from '@/uni_modules/lime-echart/components/l-echart/l-echart.vue'
import * as echarts from 'echarts'
const plot=ref(null),unit=ref('A'),message=ref('加载中')
let chart
const data=computed(()=>unit.value==='A'?[16,22,18,27,30,24]:[18,13,20,21,24,16])
const total=computed(()=>data.value.reduce((a,b)=>a+b,0))
async function start(){
 chart=await plot.value.init(echarts)
 paint()
}
function switchUnit(){unit.value=unit.value==='A'?'B':'A';paint()}
function paint(){
 if(!chart)return
 chart.setOption({animation:false,color:['#265dba'],grid:{left:32,right:16,top:16,bottom:34},
  xAxis:{type:'category',data:['08','10','12','14','16','18'],axisLabel:{interval:0}},
  yAxis:{type:'value',min:0,max:40},series:[{type:'line',data:data.value,symbolSize:8,areaStyle:{opacity:.12}}]})
 message.value=unit.value+' 机组峰值 '+Math.max(...data.value)+' kWh'
}
onResize(()=>{if(chart)requestAnimationFrame(()=>chart.resize())})
onBeforeUnmount(()=>{if(chart&&!chart.isDisposed())chart.dispose()})
</script>
<style>
.sheet{max-width:780px;margin:auto;padding:26px 16px}.brand{color:#254775;font-weight:bold;margin-bottom:32px}
.line{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}.title{font-size:24px;font-weight:bold}
.line button{background:#244d91;color:white;margin:0;padding:6px 14px;font-size:14px}
.card{margin:16px 0;padding:20px 16px;background:white;border-radius:14px}.plot{height:235px;width:100%}
.num{font-size:34px;font-weight:bold}.muted{font-size:14px;color:#48617a}
.note{background:#edf4fc;color:#204f8a;padding:12px;border-radius:10px}
</style>
