import {createApp} from 'vue'
import ElementPlus from 'element-plus'
import zh from 'element-plus/es/locale/lang/zh-cn'
import Avue from '@smallwei/avue'
import 'element-plus/dist/index.css'
import '@smallwei/avue/dist/index.css'
import './base.scss'
import './avue.scss'
export function mount(options){
 const app=createApp(options)
 app.use(ElementPlus,{locale:zh})
 app.use(Avue)
 app.mount('#app')
}
