import React,{useRef,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ConfigProvider,Row,Col,Button,Input,Checkbox,Tag,theme} from 'antd'

const records=[
  ['8041','南山书房','文具套装',12,1296],['8042','湖滨文创','黄铜书签',36,864],
  ['8043','青木集市','帆布手袋',8,472],['8044','白露文具社','线装本',50,1600],
  ['8045','云朵书屋','文具套装',5,540],['8046','文心美术馆','明信片',66,990]
]
function Orders(){
  const [query,setQuery]=useState('')
  const [sent,setSent]=useState(['8042','8045'])
  const [selected,setSelected]=useState([])
  const [notice,setNotice]=useState('')
  const dialog=useRef()
  const {token}=theme.useToken()
  const rows=records.filter(row=>row.slice(0,3).some(v=>v.includes(query.trim())))
  function change(value){setQuery(value);setSelected([]);setNotice('')}
  return <main className="wrap" style={{'--accent':token.colorPrimary,'--radius':token.borderRadiusLG+'px','--gap':token.marginLG+'px'}}>
    <header className="row between"><span className="brand">澄海供应链</span><small>华东仓 / 模拟工作台</small></header>
    <div className="row between heading"><h1>出库管理</h1><Button type="primary" disabled={!selected.length} onClick={()=>dialog.current.showModal()}>批量出库</Button></div>
    <div className="sums"><Row gutter={[16,12]}>{[['全部订单',records.length],['待出库',records.length-sent.length],['已出库',sent.length]].map(([label,count])=>
      <Col key={label} xs={8} md={8}><div className="stat row between"><span>{label}</span><b>{count}</b></div></Col>)}</Row></div>
    <section className="surface">
      <div className="row search"><Input id="query" aria-label="查询订单" value={query} onChange={e=>change(e.target.value)} placeholder="输入单号、客户或商品"/><Button onClick={()=>change('')}>重置</Button></div>
      <p id="feedback" role="status">{!rows.length?'没有匹配的订单，请重置后再试':notice||('共 '+rows.length+' 笔 · 已选 '+selected.length+' 笔')}</p>
      <div className="scroll" role="region" aria-label="出库明细，可横向滚动" tabIndex="0">
        <table><thead><tr>{['选择','单号','客户','商品','数量','货款（元）','状态'].map(t=><th key={t}>{t}</th>)}</tr></thead>
        <tbody>{rows.map(([id,buyer,product,n,value])=>{
          const done=sent.includes(id)
          return <tr key={id}><td><Checkbox aria-label={'选择 '+id} disabled={done} checked={selected.includes(id)} onChange={e=>{setNotice('');setSelected(e.target.checked?[...selected,id]:selected.filter(x=>x!==id))}}/></td>
          <td data-title="单号">{id}</td><td>{buyer}</td><td>{product}</td><td data-title="数量">{n}</td><td data-title="货款（元）">{value.toLocaleString('zh-CN',{minimumFractionDigits:2})}</td>
          <td><Tag color={done?'green':'blue'}>{done?'已出库':'待出库'}</Tag></td></tr>
        })}</tbody></table>
      </div>
    </section>
    <dialog aria-labelledby="confirm" ref={dialog}><h2 id="confirm">核对出库单</h2><p>本地演示，确认处理 {selected.join('、')} 共 {selected.length} 笔？</p>
      <div className="row"><Button onClick={()=>dialog.current.close()}>返回修改</Button><Button type="primary" onClick={()=>{
        setSent([...sent,...selected]);setNotice(selected.join('、')+' 已出库');setSelected([]);dialog.current.close()
      }}>确认出库</Button></div>
    </dialog>
  </main>
}
createRoot(document.querySelector('#app')).render(
  <ConfigProvider autoInsertSpaceInButton={false} theme={{token:{colorPrimary:'#2159c6',borderRadius:6,controlHeight:40,fontSize:16}}}>
    <Orders/>
  </ConfigProvider>
)
