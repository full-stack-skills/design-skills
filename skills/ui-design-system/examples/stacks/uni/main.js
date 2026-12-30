import Vue from 'vue'
import App from './App'
import uView from 'uview-ui'
Vue.use(uView)
App.mpType = 'app'
new Vue({...App}).$mount()
