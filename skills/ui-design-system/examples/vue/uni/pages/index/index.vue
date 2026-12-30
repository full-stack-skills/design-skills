<template>
  <view id="runtime" :data-version="runtime" class="station">
    <view class="brand"><view class="mark"></view>青屿驿站<text class="branch">海棠里店 · 演示</text></view>
    <view class="title">取件核销</view>
    <view class="ticket">
      <view class="parcel">
        <view class="between"><text>货架位置</text><text class="pill">{{done?'已交付':'待领取'}}</text></view>
        <view class="shelf">B-17 <text class="sub">/ 03 层</text></view>
        <view class="barcode"></view>
        <view class="between"><text>YT 0782 4196</text><text>中件 · 1 件</text></view>
      </view>
      <view class="code">
        <view class="label">取件码</view>
        <view class="hint">请核对面单和包裹数量，演示码为 3716。</view>
        <u-input v-if="!verified" v-model="pin" type="number" maxlength="4" placeholder="输入四位数字" fontSize="20px" :customStyle="{padding:'12px'}" @change="error=false"/>
        <view v-else class="masked">••••　尾号 96</view>
        <view id="result" :class="{error}" role="status">{{done?'已交付 1 件，货位已释放':verified?'核对成功，请当面交付包裹':error?'取件码不匹配，请重新输入':'仅用于本地演示，无真实物流操作'}}</view>
        <u-button v-if="!done" color="#086283" :customStyle="{height:'48px'}" :text="verified?'确认交付':'核对取件码'" @click="submit"/>
        <u-button v-else plain color="#086283" text="重新演示" @click="reset"/>
      </view>
    </view>
  </view>
</template>
<script>
import Vue from 'vue'
export default {
  data(){return {runtime:Vue.version+'/'+uni.$u.config.version,pin:'',error:false,verified:false,done:false}},
  methods:{
    submit(){
      if(this.done)return
      if(this.verified){this.done=true;return}
      this.verified=String(this.pin)==='3716'
      this.error=!this.verified
    },
    reset(){this.pin='';this.verified=this.done=this.error=false}
  }
}
</script>
<style>
.station{max-width:860px;margin:auto;padding:calc(24px + env(safe-area-inset-top)) 36rpx calc(32px + env(safe-area-inset-bottom));font-size:16px}
.brand,.between{display:flex;align-items:center;gap:10px}
.brand{font-weight:bold}.mark{width:21px;height:21px;background:#086283;box-shadow:inset 0 -7px #49bcba;border-radius:50% 50% 4px 4px}
.branch{margin-left:auto;color:#45616d;font-size:14px;font-weight:400}
.title{margin:52rpx 0 30rpx;font-size:30px;font-weight:700}
.ticket{overflow:hidden;border-radius:18px;background:white;box-shadow:0 14px 40px #1445610c}
.parcel,.code{padding:26px 22px}
.parcel{background:#0b4053;color:#e4f9ff;display:flex;flex-direction:column;justify-content:center}
.between{justify-content:space-between;font-size:14px}
.pill{padding:4px 10px;border-radius:20px;background:#d1f7e9;color:#135441}
.shelf{font-size:52px;font-weight:650;letter-spacing:1px;margin:10px 0 22px}
.sub{font-size:20px;color:#a5d6de}
.barcode{height:31px;background:repeating-linear-gradient(90deg,#defaff 0 2px,transparent 2px 5px,#defaff 5px 6px,transparent 6px 8px,#defaff 8px 12px,transparent 12px 16px,#defaff 16px 17px,transparent 17px 24px);margin-bottom:8px}
.label{font-size:20px;font-weight:bold}.hint,#result{font-size:14px;line-height:1.6;color:#48636b;margin:8px 0 18px}
#result.error{color:#af321d}.masked{font-size:20px;padding:14px 0}
@media(min-width:700px){.ticket{display:grid;grid-template-columns:1fr 1.2fr}.code,.parcel{padding:32px}.station{padding-inline:28px}}
</style>
