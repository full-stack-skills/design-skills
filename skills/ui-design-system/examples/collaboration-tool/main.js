// 看板数据仅存在当前页面。用户输入通过 textContent 输出。
const stages = ['待处理','进行中','已完成']
const tasks = [
  {name:'交付清单', owner:'陈夏', tag:'运营', note:'核对三家门店的到货时间', stage:0},
  {name:'拍摄帆布袋细节',owner:'林森',tag:'摄影',note:'补拍内袋和肩带两张特写',stage:0},
  {name:'商品详情校对', owner:'余米', tag:'内容', note:'检查尺寸说明和洗护标签',stage:1},
  {name:'橱窗陈列方案',owner:'陈夏',tag:'运营',note:'确认临街展示位与灯光',stage:1},
  {name:'主色样确认',owner:'林森',tag:'设计',note:'已归档布料与包装色样',stage:2}
]
const app = document.querySelector('#app')
app.innerHTML = `<main class="wrap">
  <header class="row between"><span class="brand">协作空间</span><small>产品组 · 本地演示</small></header>
  <h1>春季上新</h1>
  <div class="row between tools"><span id="feedback" role="status"></span><button id="undo" disabled>撤销移动</button></div>
  <div class="board">${stages.map((s,i)=>`<section id="lane${i}"><h2>${s} <span></span></h2><div class="cards"></div></section>`).join('')}</div>
  <dialog aria-labelledby="subject"><form>
    <h2 id="subject"></h2><label>任务备注<textarea id="note" rows="4" maxlength="180"></textarea></label>
    <label>当前阶段<select id="stage">${stages.map((s,i)=>`<option value="${i}">${s}</option>`).join('')}</select></label>
    <div class="row"><button type="button" id="cancel">取消</button><button class="primary">保存变更</button></div>
  </form></dialog></main>`
const get = s => document.querySelector(s)
const dialog=get('dialog'), undo=get('#undo')
let editing, previous
function render(message){
  stages.forEach((_,i)=>{
    const lane=get('#lane'+i)
    const items=tasks.filter(t=>t.stage===i)
    lane.querySelector('h2 span').textContent=items.length
    lane.querySelector('.cards').replaceChildren(...items.map(t=>{
      const card=document.createElement('button')
      card.innerHTML='<small></small><strong></strong><span></span><b></b>'
      card.querySelector('strong').textContent=t.name
      card.querySelector('small').textContent=t.tag
      card.querySelector('span').textContent=t.note
      card.querySelector('b').textContent=t.owner
      card.setAttribute('aria-label','编辑 '+t.name)
      card.id='item'+tasks.indexOf(t)
      card.onclick=()=>{
        editing=t
        get('#subject').textContent=t.name
        get('#note').value=t.note
        get('#stage').value=t.stage
        dialog.showModal()
      }
      return card
    }))
  })
  get('#feedback').textContent=message
  undo.disabled=!previous
  if(editing) get('#item'+tasks.indexOf(editing)).focus()
}
get('#cancel').onclick=()=>dialog.close()
get('form').onsubmit=e=>{
  e.preventDefault()
  const stage=Number(get('#stage').value)
  previous=editing.stage===stage ? null : {task:editing,before:{...editing}}
  Object.assign(editing,{stage,note:get('#note').value.trim()})
  dialog.close()
  render(editing.name+' 已保存到「'+stages[stage]+'」')
}
undo.onclick=()=>{
  if(!previous)return
  editing=Object.assign(previous.task,previous.before)
  previous=null
  render('已撤销，恢复原阶段和备注')
}
render('共 5 项任务 · 选择卡片编辑进度和备注')
