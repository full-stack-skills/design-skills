import {createApp,version} from 'vue'
import {Button,Tag,ConfigProvider,Modal,Input,version as lib} from 'ant-design-vue'
import '../layout.css'
import './finance.css'

createApp({
  components:{AButton:Button,ATag:Tag,AConfigProvider:ConfigProvider,AModal:Modal,ATextarea:Input.TextArea},
  data:()=>({runtime:version+'/'+lib,open:false,reason:'',error:false,status:'',theme:{token:{colorPrimary:'#563baa',controlHeight:44,borderRadius:8,fontSize:16}}}),
  methods:{
    finish(){
      if(!this.reason.trim()){this.error=true;return}
      this.status='已退回 · '+this.reason.trim()
      this.open=false
    },
    reset(){this.status=this.reason='';this.error=false}
  },
  template:`<a-config-provider :theme="theme"><main id="runtime" :data-version="runtime">
    <header><b>简行财务</b>华东区 / 费用审批</header>
    <h1>差旅报销审批</h1><p class="muted">陈予 · 市场部　 /　编号 BX-0581</p>
    <div class="columns">
      <section class="panel">
        <div class="line"><h2>杭州客户回访</h2><a-tag :color="status?'default':'purple'">{{status?status.split(' · ')[0]:'待审批'}}</a-tag></div>
        <p class="muted">6 月 10 日至 11 日 · 共 2 天</p>
        <div class="line item" v-for="row in [['高铁往返','438.00'],['住宿一晚','380.00'],['市内交通','62.50']]" :key="row[0]"><span>{{row[0]}}</span><b>¥ {{row[1]}}</b></div>
      </section>
      <aside class="panel">
        <small>报销金额（元）</small><div class="amount">¥ 880.50</div>
        <p class="tip">市内交通仅附付款凭证，请核对行程单。</p>
        <p id="result" role="status" :class="{success:status}">{{status||'本地演示，不会发起真实付款'}}</p>
        <div v-if="!status" class="actions"><a-button @click="open=true">退回补充</a-button><a-button type="primary" @click="status='已通过 · 待付款'">通过审批</a-button></div>
        <a-button v-else @click="reset">重新演示</a-button>
      </aside>
    </div>
    <a-modal v-model:open="open" title="退回报销单" ok-text="确认退回" cancel-text="取消" @ok="finish" @cancel="error=false">
      <label class="label" for="reason">退回原因</label>
      <a-textarea id="reason" v-model:value="reason" :rows="3" :maxlength="80" placeholder="说明需要补齐的材料" @input="error=false"/>
      <p class="error" v-if="error" role="alert">请填写退回原因</p>
    </a-modal>
  </main></a-config-provider>`
}).mount('#app')
