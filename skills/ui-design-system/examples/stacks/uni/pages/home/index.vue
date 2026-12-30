<template>
 <view class="sheet">
  <view class="brand">麦屿烘焙　/　经营分析</view>
  <view class="line"><view class="title">门店订单周报</view><u-button color="#146752" :customStyle="{width:'106px',margin:0}" @click="change">{{west?'切换东店':'切换西店'}}</u-button></view>
  <view class="card">
    <view class="sub">{{west?'西店':'东店'}} · 本周完成订单</view>
    <view class="num">{{total}} <text class="sub">单</text></view>
    <view id="plot"><canvas :key="width" canvas-id="trend" id="trend" :style="{width:width+'px',height:'228px'}"></canvas></view>
    <view class="note" id="feedback">周日 {{values[6]}} 单　·　周峰值 {{peak}} 单</view>
  </view>
  <view class="sub">周一至周日 · 演示数据 · 已排除取消订单</view>
 </view>
</template>
<script>
import uCharts from '@qiun/ucharts/u-charts.js'
export default {
 data(){return {west:false,width:280}},
 computed:{
  values(){return this.west?[35,21,46,42,40,38,62]:[52,46,70,56,75,89,82]},
  total(){return this.values.reduce((a,b)=>a+b,0)},
  peak(){return Math.max(...this.values)}
 },
 onReady(){
  // #ifdef H5
  this.observer=new ResizeObserver(()=>this.draw())
  this.observer.observe(this.$el.querySelector('#plot'))
  // #endif
  this.draw()
 },
 onUnload(){if(this.observer)this.observer.disconnect()},
 onResize(){this.draw()},
 methods:{
  change(){this.west=!this.west;this.draw()},
  draw(){
   this.$nextTick(()=>uni.createSelectorQuery().in(this).select('#plot').boundingClientRect(rect=>{
    if(!rect || !rect.width)return
    this.width=Math.floor(rect.width)
    this.$nextTick(()=>{this.chart=new uCharts({type:'column',context:uni.createCanvasContext('trend',this),
      width:this.width,height:228,animation:false,legend:{show:false},colors:['#19745d'],padding:[20,10,0,0],
      categories:['一','二','三','四','五','六','日'],series:[{name:'订单',color:'#19745d',data:this.values}],
      yAxis:{data:[{min:0,max:100}]},extra:{column:{width:18}}})})
   }).exec())
  }
 }
}
</script>
<style>
.sheet{max-width:780px;margin:auto;padding:26px 16px}.brand{font-size:17px;color:#19554b;font-weight:bold;margin-bottom:32px}
.line{display:flex;gap:10px;align-items:center;justify-content:space-between;flex-wrap:wrap}.title{font-size:24px;font-weight:bold}
.card{padding:20px 16px;border-radius:16px;background:white;margin:16px 0}
.num{font-size:36px;font-weight:bold;margin:4px 0 14px}.sub{font-size:14px;color:#506576}
.note{margin-top:16px;background:#e9f6ef;color:#145645;padding:14px;border-radius:8px;font-size:14px}
</style>
