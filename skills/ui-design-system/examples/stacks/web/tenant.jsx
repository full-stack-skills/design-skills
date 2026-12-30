import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Button,Radio,Tag,version} from 'antd'
import 'antd/dist/antd.css'
import './base.scss'
function Tenant(){
 const [id,set]=useState(0),[done,finish]=useState([false,false])
 const site=['北区','南区'][id]
 const tasks=['核对入驻资料','补齐店铺凭证']
 return <div data-lib={version}><header><b>行川云</b>租户运营 / 本地演示</header><h1>运营工作台</h1>
 <p className="info">当前租户 · {site}　切换后仅显示该区域的事项</p>
 <Radio.Group size="large" value={id} onChange={e=>set(e.target.value)} options={[{label:'北区',value:0},{label:'南区',value:1}]} optionType="button" buttonStyle="solid"/>
 <div className="layout"><section className="box"><small>待办事项</small><div className="number">{done[id]?0:1}</div><small>{site} · {id?'滨湖店':'云山店'}</small></section>
 <section className="box"><div className="spread"><h2>{tasks[id]}</h2><Tag color={done[id]?'green':'blue'}>{done[id]?'已处理':'待复核'}</Tag></div>
 <p id="feedback" role="status">{site}{done[id]?'已处理，暂无待办':'待复核 1 项'}</p>
 <Button type="primary" size="large" disabled={done[id]} onClick={()=>finish(done.map((v,i)=>i===id||v))}>完成复核</Button></section></div></div>
}
createRoot(document.getElementById('app')).render(<Tenant/>)
