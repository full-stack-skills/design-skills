import {createApp,version} from 'vue'
import {ConfigProvider,Stepper,Button,version as lib} from 'vant'
import 'vant/es/style/base.css'
import 'vant/es/button/index.css'
import 'vant/es/stepper/index.css'
import '../layout.css'
import './bakery.css'

createApp({
  components:{VanConfigProvider:ConfigProvider,VanStepper:Stepper,VanButton:Button},
  data:()=>({runtime:version+'/'+lib,count:1,short:false,done:false,vars:{primaryColor:'#ae431f',buttonPrimaryBackground:'#ae431f',buttonPrimaryBorderColor:'#ae431f',stepperButtonSize:'44px'}}),
  methods:{
    reserve(){
      if(this.count>1){this.short=true;return}
      this.done=true
    },
    reset(){this.done=this.short=false;this.count=1}
  },
  template:`<van-config-provider :theme-vars="vars"><main id="runtime" :data-version="runtime">
    <header><b>麦屿烘焙</b>南街店 · 自提</header>
    <div class="columns">
      <section>
        <svg viewBox="0 0 400 246" role="img" aria-label="一只割纹金黄的手工面包">
          <rect width="400" height="246" fill="#f2ddbb"/><path d="M0 154L400 60V246H0" fill="#dcc59f"/>
          <ellipse cx="209" cy="169" rx="150" ry="51" fill="#bf966f"/>
          <ellipse cx="200" cy="146" rx="149" ry="62" fill="#fff6dc"/>
          <ellipse cx="200" cy="147" rx="131" ry="49" fill="#f0ddbf"/>
          <g transform="rotate(-12 200 130)"><path d="M84 126C84 28 305 14 316 126C324 201 81 207 84 126" fill="#994118"/>
          <ellipse cx="199" cy="110" rx="113" ry="62" fill="#ce7128"/>
          <path d="M120 131Q125 70 196 53Q151 86 120 131M172 154Q181 81 247 59Q204 101 172 154M231 151Q244 98 285 78Q258 115 231 151" fill="#ffe2a1"/>
          <path d="M125 126Q144 84 176 67M180 144Q194 100 229 73M239 140L275 89" stroke="#a64e1b" stroke-width="4" stroke-linecap="round" fill="none"/></g>
        </svg>
        <h1>海盐酸面包</h1><p class="muted">天然酵母 · 350g / 份 · 含麸质</p>
      </section>
      <section class="panel">
        <h2>今日 16:00 – 18:00 自提</h2>
        <p class="muted">南街 21 号 · 凭取餐号领取</p>
        <div class="line qty"><span>¥ 28 / 份</span><van-stepper v-model="count" :disabled="done" :max="short?count:5" :min="1" disable-input integer button-size="44px" input-width="36px"/></div>
        <div class="line"><span>合计</span><b id="total">¥ {{count*28}}</b></div>
        <p id="result" role="status" :class="{error:short&&count>1,success:done}">{{done?'已预留 · 取餐号 A16':short?(count>1?'库存仅剩 1 份，请调减数量':'已调为 1 份，请重新确认'):'模拟预留，不会扣款'}}</p>
        <van-button v-if="!done" type="primary" block round @click="reserve">确认自提</van-button>
        <van-button v-else block round @click="reset">重新演示</van-button>
      </section>
    </div>
  </main></van-config-provider>`
}).mount('#app')
