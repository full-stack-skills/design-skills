document.querySelector('#app').innerHTML=`<main class="wrap">
  <header class="row between"><span class="brand">野外手记</span><button id="font">大字阅读</button></header>
  <div class="book">
  <nav aria-label="文章目录"><h2>本期目录</h2>
    <div class="row"><input aria-label="搜索章节" type="search" placeholder="搜索章节"><button id="clear">清除</button></div>
    <p role="status" id="feedback"></p>
    <a href="#light">01 观察山影</a>
    <a href="#exposure">02 曝光补偿</a>
    <a href="#frame">03 控制画面边缘</a>
  </nav>
  <article>
    <p class="eyebrow">摄影入门　/　第 07 期</p>
    <h1>在山间等一束光</h1>
    <p class="meta">文与插图　林川　·　山野摄影手册</p>
    <figure><svg viewBox="0 0 760 300" role="img" aria-label="夕阳下，三层山脊由远及近逐渐变深">
      <rect width="760" height="300" fill="#f5d7ae"/><circle cx="498" cy="104" r="62" fill="#fff3d4"/>
      <path d="M0 89 72 67 122 82 172 72 288 146 380 102 421 126 461 107 510 128 666 55 760 84V300H0Z" fill="#d99569"/>
      <path d="M0 75 50 101 134 110 251 173 323 159 406 186 462 171 622 203 760 160V300H0Z" fill="#995f49"/>
      <path d="M0 258 156 214 259 226 348 204 393 212 471 170 551 151 626 128 679 132 760 100V300H0Z" fill="#415954"/>
      <path d="M0 196 55 179 134 218 198 212 272 247 376 239 454 265 578 300H0Z" fill="#203c3a"/>
      <path d="m255 70q9-3 13 5 5-9 14-9m13-18q7-2 11 4 4-7 11-8" stroke="#713e26" stroke-width="2" fill="none"/>
    </svg><figcaption>岭线之间，明暗的交界比山峰更能引导视线。</figcaption></figure>
    <section id="light"><h2>01　观察山影</h2><p>把相机留在包里，先看一分钟。太阳落到山脊背后时，眼前的山坡会先暗下来，远处的草地还亮着。试着找到画面里最亮的一小块地方。</p><p>以这块亮处为起点，沿着山脊移动视线。如果一条小路恰好把近景和远山连起来，它就能替观看者指路。</p></section>
    <section id="exposure"><h2>02　曝光补偿</h2><p>对准亮处拍一张，再把曝光补偿调低三分之一挡。比较两张照片的云层和背阴处，看看哪张留下了你想保留的细节。</p><p>试拍时保持构图不变。这样，你看到的差异主要来自光线和曝光的变化。</p></section>
    <section id="frame"><h2>03　控制画面边缘</h2><p>按下快门前，沿取景框四边看一圈。边缘的一根亮枝条很容易抢走视线。左右移动半步，观察它能否退出画面。</p><p>最后留一张稍宽的构图。回去翻看时，你会知道当时把哪些细节留在了画面之外。</p></section>
    <a href="#app">返回目录 ↑</a>
  </article></div></main>`
const query=document.querySelector('input'), font=document.querySelector('#font')
const links=[...document.querySelectorAll('nav a')]
function filter(){
  links.forEach(a=>a.hidden=!a.textContent.includes(query.value.trim()))
  document.querySelector('#feedback').textContent=links.every(a=>a.hidden)?'无匹配章节，清除后查看全部':''
}
query.oninput=filter
document.querySelector('#clear').onclick=()=>{query.value='';filter();query.focus()}
font.onclick=()=>{
  const large=document.querySelector('article').classList.toggle('large')
  font.textContent=large?'标准字号':'大字阅读'
  if(links.some(a=>a.hash===location.hash))document.querySelector(location.hash).scrollIntoView()
}
