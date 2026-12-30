import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Column} from '@ant-design/charts'
import './base.scss'
function Sales(){
 const [key,set]=useState(0)
 const data=['茶饮','面包','简餐','咖啡'].map((label,i)=>({label,value:[[124,98,76,152],[85,70,120,82]][key][i]}))
 return <div style={{'--accent':'#583a97'}}><header><b>麦屿商业</b>渠道分析 / 演示</header><h1>品类销售分析</h1>
 <small>本周成交件数 · 不含退款订单</small><div className="layout">
 <section className="box"><h2>销售渠道</h2><div className="actions">{['线下','线上'].map((t,i)=><button className="action" key={t} aria-pressed={i===key} onClick={()=>set(i)}>{t}</button>)}</div>
 <p id="feedback" role="status">共 {data.reduce((s,d)=>s+d.value,0)} 件</p>
 {data.map(d=><div className="entry spread" key={d.label}>{d.label}<b>{d.value}</b></div>)}</section>
 <section className="box"><h2>品类对比</h2><div className="plot"><Column data={data} xField="label" yField="value" style={{fill:'#6645aa',radiusTopLeft:5,radiusTopRight:5}} animate={false} scale={{y:{domain:[0,180]}}} axis={{y:{title:false},x:{title:false}}} /></div></section>
 </div></div>
}
createRoot(document.getElementById('app')).render(<Sales/>)
