import React, {useState} from 'react'
import {createRoot} from 'react-dom/client'
import 'antd-mobile/es/global'
import Button from 'antd-mobile/es/components/button'

const dates = ['周六 17','周日 18','周一 19']
function Booking() {
  const [day,setDay]=useState(dates[0])
  const [time,setTime]=useState('')
  const [reserved,setReserved]=useState(false)
  const [lost,setLost]=useState(false)
  const [hint,setHint]=useState('请选择一个开始时间')
  function confirm() {
    if (day===dates[1] && time==='14:00') {
      setLost(true)
      setTime('')
      setHint('14:00 刚被约满，请改选其他时间。')
      return
    }
    setReserved(true)
    setHint('已预约 · '+day+' '+time+'，请提前 10 分钟到店。')
  }
  return <main className="wrap">
    <header className="row between"><span className="brand">陶里手作</span><small>东湖店 · 模拟预约</small></header>
    <div className="booking">
      <section>
        <svg className="pot" viewBox="0 0 460 270" aria-hidden="true">
          <defs><linearGradient id="clay"><stop stopColor="#823f28"/><stop offset=".5" stopColor="#cd6940"/><stop offset="1" stopColor="#ed9868"/></linearGradient></defs>
          <path fill="#ebd6b9" d="M0 0h460v270H0z"/><circle fill="#fff3d2" cx="327" cy="99" r="77"/>
          <path d="M0 203L460 154V270H0" fill="#d5b490"/><ellipse cx="213" cy="229" rx="169" ry="15" fill="#b38868"/>
          <path d="M97 55h85c-14 64 55 50 27 153q-5 24-70 24t-70-24C40 105 111 119 97 55" fill="url(#clay)"/>
          <ellipse fill="#65331e" cx="139" cy="55" rx="43" ry="8"/>
          <path d="M59 161q81 20 160 0m-159 9q80 21 157 0" stroke="#f6c08b" strokeWidth="4" fill="none"/>
          <path d="M195 152q5 77 73 77t73-77" fill="#355e54"/><ellipse cx="268" cy="152" rx="73" ry="13" fill="#f6dfb7" stroke="#355e54" strokeWidth="5"/>
          <path d="M329 155q38-55 64-124m-45 94q54-18 69-50" stroke="#334f46" strokeWidth="3" fill="none"/>
          <g fill="#537364"><ellipse cx="370" cy="67" rx="9" ry="30" transform="rotate(-20 370 67)"/><ellipse cx="399" cy="104" rx="30" ry="10" transform="rotate(-18 399 104)"/><ellipse cx="398" cy="38" rx="11" ry="28" transform="rotate(37 398 38)"/></g>
        </svg>
        <h1>手拉坯体验课</h1><p>90 分钟 · 含材料与单件烧制</p>
        <p className="meta">适合初次体验，成品约两周后到店自取。</p>
      </section>
      <section className="surface">
        <h2>选个合适的时间</h2><p className="meta">10 月 · 每场限 6 人</p>
        <div className="choices">{dates.map(d=><button key={d} disabled={reserved} aria-pressed={day===d} onClick={()=>{setDay(d);setTime('');setHint('请选择一个开始时间')}}>{d}</button>)}</div>
        <h3>可选场次</h3>
        <div className="choices">{['09:30','11:00','14:00','15:30','17:00','19:30'].map(t=>{
          const full=t==='11:00'||(t==='14:00'&&day===dates[1]&&lost)
          return <button key={t} aria-pressed={time===t} disabled={reserved||full} onClick={()=>{setTime(t);setHint(day+' · '+t+' 开始')}}>{t}{full?' 已满':''}</button>
        })}</div>
        <p id="feedback" role="status">{hint}</p>
        <div className="row between"><strong>¥ 168 <small>/ 人</small></strong>
        <Button color="primary" size="large" disabled={!time} onClick={reserved?()=>{setReserved(false);setTime('');setHint('已取消，可重新预约')}:confirm}>{reserved?'取消预约':'确认预约'}</Button></div>
      </section>
    </div>
  </main>
}
createRoot(document.querySelector('#app')).render(<Booking/>)
