import {createApp,version} from 'vue'
import {ElButton} from 'element-plus/es/components/button/index.mjs'
import {ElConfigProvider} from 'element-plus/es/components/config-provider/index.mjs'
import {ElRadioGroup,ElRadio} from 'element-plus/es/components/radio/index.mjs'
import {version as lib} from 'element-plus/es/version.mjs'
import 'element-plus/theme-chalk/base.css'
import 'element-plus/theme-chalk/el-button.css'
import 'element-plus/theme-chalk/el-radio.css'
import 'element-plus/theme-chalk/el-radio-group.css'
import '../layout.css'
import './dispatch.css'

createApp({
  components:{ElButton,ElConfigProvider,ElRadioGroup,ElRadio},
  data:()=>({runtime:version+'/'+lib,worker:'',busy:false,done:false}),
  methods:{
    assign(){
      if(this.worker==='陈然'){this.busy=true;this.worker='';return}
      if(this.worker)this.done=true
    },
    reset(){this.worker='';this.busy=this.done=false}
  },
  template:`<el-config-provider size="large"><main id="runtime" :data-version="runtime">
    <header><b>青桥物业</b>维修中心 / 派单台</header>
    <h1>安排上门维修</h1><p class="muted">今日 14:00 – 16:00　·　业主已预约</p>
    <div class="columns">
      <article class="panel">
        <div class="line"><small>WO-2068</small><strong>{{done?'已派单':'待派单'}}</strong></div>
        <h2>厨房水槽漏水</h2>
        <p>溪岸花园 · 3 栋 1202</p>
        <div class="brief">水槽下方接口渗水，已关闭角阀。请携带密封垫和替换软管。</div>
        <small>工种　水电维修　 /　预计 45 分钟</small>
      </article>
      <section class="panel">
        <h2>选择维修员</h2>
        <el-radio-group v-model="worker" aria-label="选择维修员" :disabled="done">
          <el-radio value="陈然" :disabled="busy" border>陈然</el-radio>
          <el-radio value="吴青" border>吴青</el-radio>
        </el-radio-group>
        <p class="muted">陈然 · 驻点 3 栋　{{busy?'已占用':done&&worker==='陈然'?'已分配':'待核实'}}</p>
        <p class="muted">吴青 · 驻点 6 栋　{{done?'已分配':'可接单'}}</p>
        <p id="result" role="status" :class="{error:busy&&!worker,success:done}">{{done?'已派给'+worker+' · 14:00 上门':busy&&!worker?'档期冲突，陈然已接其他工单，请重新选择':worker?'已选 '+worker+'，确认后分配本单':'选择一人后可确认，本地演示'}}</p>
        <el-button v-if="!done" type="primary" :disabled="!worker" @click="assign">确认派单</el-button>
        <el-button v-else @click="reset">重新演示</el-button>
      </section>
    </div></main></el-config-provider>`
}).mount('#app')
