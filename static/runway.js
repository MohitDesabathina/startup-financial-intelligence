'use strict';
const h=React.createElement;
const {useState,useEffect,useRef}=React;
const fmt=(digits=0)=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',minimumFractionDigits:digits,maximumFractionDigits:digits});
const round=fmt(),full=fmt(2);
const usd=n=>round.format(n/100), exact=n=>full.format(n/100);
const compact=n=>(n/100).toLocaleString('en-US',{style:'currency',currency:'USD',notation:'compact',maximumFractionDigits:1});
const percent=n=>(n*100).toFixed(1)+'%';
const text=s=>h('p',null,s);
const nameOf=r=>r.inputs.name+' · '+r.id.slice(0,6);
const axes={cash:'Closing cash',revenue:'Revenue',burn:'Net burn',income:'Net income'};
const monthOf=n=>n?'M'+n:'None';
const fields=[['New per month','new',40,0,5000],['Churn (%)','churn',4,0,100],
  ['Price ($)','price',90,1,10000],['Payroll ($)','payroll',42000,0,1000000]];
async function call(url,body) {
  const options=body===undefined?{}:{
    method:'POST',headers:{'Content-Type':'application/json','X-Lab':'local'},body:JSON.stringify(body)
  };
  const r=await fetch(url,{...options,cache:'no-store',signal:AbortSignal.timeout(20000)});
  if(!r.ok)throw Error({
    422:'Check input limits and use only letters, numbers, spaces and hyphens in the scenario label.',
    409:'That ID is already attached to another scenario. Reload its saved inputs.',
    503:'Local storage unavailable. Check the registry before retrying.'
  }[r.status]||'Could not load local results. Try again.');
  return r.json();
}
function Theme(){
  const [dark,set]=useState(()=>{
    if(location.hash)return location.hash==='#dark';
    try{return localStorage.dark==='true'}catch{return false}
  });
  useEffect(()=>{
    document.body.classList.toggle('dark',dark);
    try{localStorage.dark=String(dark)}catch{}
  },[dark]);
  return h('button',{onClick:()=>set(!dark)},dark?'Light mode':'Dark mode');
}
function table(id,name,head,rows) {
  return h('div',{className:'scroll',tabIndex:0,role:'region','aria-label':name},
    h('table',{id,'aria-label':name},
      h('thead',null,h('tr',null,...head.map(k=>h('th',{key:k,scope:'col'},k)))),
      h('tbody',null,...rows.map((r,i)=>h('tr',{key:i},...r.map((v,j)=>h('td',{key:j},v)))))));
}

function metrics(pairs,cls='stats'){
  return h('dl',{className:cls},...pairs.map(([k,v,hint])=>
    h('div',{key:k},h('dt',null,k),h('dd',null,v,hint?h('small',null,hint):null))));
}
function Assumptions({run,save,busy,msg}){
  function field(label,name,initial,min,max) {
    return h('label',{key:name},label,h('input',{name,required:true,type:'number',step:1,min,max,
      defaultValue:run?.inputs[name]??initial}));
  }
  return h('section',null,h('h2',null,'Scenario assumptions'),
    text('Opening cash $350,000 · Debt $50,000'),
    h('form',{key:run?.id,onSubmit:save},
      h('label',null,'Scenario',h('input',{name:'name',required:true,maxLength:32,defaultValue:run?.inputs.name??'Base'})),
      h('div',{className:'inputs'},...fields.map(f=>field(...f))),
      field('Month 4 raise ($)','round',200000,0,10000000),
      field('Pre-money value ($)','valuation',1800000,10000,100000000),
      field('Month 6 extra cost ($)','spike',25000,0,1000000),
      h('button',{disabled:busy,className:'primary'},'Save forecast'),
      h('output',{role:'status'},msg)),
    text('Edits create a new snapshot on save. Charts and exports use the saved assumptions.'));
}
function Saved({scenarios,open,active,busy}) {
  const [query,search]=useState('');
  const rows=scenarios.filter(r=>(r.name+' '+r.id).toLowerCase().includes(query.trim().toLowerCase()));
  return h('section',{id:'saved'},
    h('div',{className:'row'},h('h2',null,'Recent scenarios'),h('span',{className:'label'},scenarios.length+' / 40')),
    h('label',null,'Find a saved scenario',h('input',{id:'search',type:'search',placeholder:'Label or ID',value:query,onChange:e=>search(e.target.value)})),
    rows.length?h('ul',null,...rows.map(r=>h('li',{key:r.id},h('button',{disabled:busy,'aria-pressed':active===r.id,
      onClick:()=>open(r.id)},r.name,h('code',null,r.id.slice(0,8)))))):text(scenarios.length?'No matches. Change the search text.':'No saved scenarios yet.'));
}

function Trend({run,series,other,label,month,select}) {
  const points=run.months.map(m=>m[series]);
  const span=[...points,...(other||[])];
  const lo=Math.min(0,...span),hi=Math.max(0,...span),range=Math.max(100,hi-lo);
  const x=i=>83+i*29, y=n=>12+(hi-n)*178/range;
  const line=values=>values.map((v,i)=>[x(i),y(v)].join(',')).join(' ');
  const current=points[month-1];
  return h(React.Fragment,null,
    h('div',{className:'legend'},
      h('span',{className:'plus'},'━━ '+nameOf(run)),
      other?h('span',{className:'benchmark'},'┄┄ '+label):null),
    h('div',{className:'graph'},
      h('svg',{className:'chart',viewBox:'0 0 784 225',role:'img','aria-label':axes[series]+' across 24 months. Use the month selector for exact amounts.'},
        ...[0,.25,.5,.75,1].map(t=>{
          const n=hi-t*range;
          return h('g',{key:t},
            h('text',{x:62,y:y(n)+4,textAnchor:'end'},compact(n)),
            h('line',{x1:69,x2:765,y1:y(n),y2:y(n),stroke:'var(--rule)',strokeDasharray:'4 3'}));
        }),
        h('line',{x1:69,x2:765,y1:y(0),y2:y(0),stroke:'var(--muted)'}),
        h('line',{x1:x(month-1),x2:x(month-1),y1:8,y2:196,stroke:'var(--muted)',strokeDasharray:'5 3'}),
        other?h('polyline',{points:line(other),fill:'none',stroke:'var(--violet)',strokeWidth:2.5,strokeDasharray:'6 4'}):null,
        h('polyline',{points:line(points),fill:'none',stroke:'var(--accent)',strokeWidth:2.8}),
        ...points.map((v,i)=>h('g',{key:i},
          h('circle',{cx:x(i),cy:y(v),r:i===month-1?6:3,stroke:'var(--paper)',strokeWidth:1,fill:series==='cash'&&v<0?'var(--orange)':'var(--accent)'}),
          i===0||(i+1)%3===0?h('text',{x:x(i),y:216,textAnchor:'middle'},'M'+(i+1)):null,
          h('rect',{className:'plot',x:x(i)-14,y:3,width:28,height:196,fill:'transparent',onClick:()=>select(i+1)},
            h('title',null,'Month '+(i+1)+' · '+exact(v))))))),
    h('label',null,'Month '+month+' of 24',h('input',{id:'month',type:'range',min:1,max:24,value:month,onChange:e=>select(Number(e.target.value))})),
    h('div',{className:'bars'},...points.map((v,i)=>h('button',{key:i,onClick:()=>select(i+1),
      'aria-label':'Month '+(i+1)+' '+series+' '+exact(v),'aria-pressed':month===i+1,className:series==='cash'&&v<0?'minus':''},'M'+(i+1)))),
    h('div',{className:'box','aria-live':'polite'},
      h('div',{className:'row'},h('b',null,axes[series]+' · M'+month),h('b',null,exact(current))),
      other?h('p',null,label+' · '+exact(other[month-1])+' · Active minus comparison '+exact(current-other[month-1])):null));
}
function Bridge({m}) {
  const residual=m.opening+m.operations-m.capex+m.funding-m.principal-m.cash;
  return h('section',{id:'bridge'},
    h('div',{className:'row'},h('h2',null,'Cash bridge · Month '+m.month),m.anomaly?h('strong',{className:'flag'},'Cost spike'):null),
    metrics([['Opening cash',exact(m.opening)],['Operations',exact(m.operations)],['Equipment',exact(-m.capex)],
      ['New capital',exact(m.funding)],['Debt principal',exact(-m.principal)],['Closing cash',exact(m.cash)]],'line-items'),
    h('p',{className:residual?'warning':'info'},'Unexplained cash difference '+exact(residual)+' · Net burn '+exact(m.burn)),
    text('Burn excludes financing. Negative burn means operations more than covered equipment purchases.'),
    m.anomaly?text('Expenses exceeded 135% of the preceding three-month median.'):null);
}
function Stress({run,compare,choose}) {
  if(!run.stress || !run.liquidity)return h('section',{id:'stress'},h('h2',null,'Legacy scenario'),
    text('This saved version has no stress paths. Save a new copy to run stress tests.'));
  const l=run.liquidity;
  return h('section',{id:'stress'},h('h2',null,'Liquidity stress tests'),
    text('Select a case to overlay its closing cash. These are fixed changes in assumptions, without assigned probabilities.'),
    table('stress-cases','Liquidity scenarios',['Case','First deficit','Cash low','Gap before funding','M24 cash'],
      [l,...run.stress].map((a,i)=>[
        i?h('button',{'aria-pressed':compare==='stress:'+(i-1),onClick:()=>choose('stress:'+(i-1))},a.name):'Saved forecast',
        monthOf(a.exhausted),usd(a.minimumCash)+' · M'+a.minimumMonth,usd(a.preFundingGap),usd(a.closingCash)])),
    text('The gap is the largest month-end deficit before funding, or across all 24 months if no round occurs. A later recovery cannot erase an earlier deficit.'),
    metrics([['First nonnegative income',monthOf(l.breakEvenMonth)],['M24 break-even customers',l.breakEvenCustomers??'—'],
      ['M24 income ≥ 0',l.feasible?'Yes':'No']],'line-items'),
    text('The customer threshold covers modeled month 24 expenses, interest and depreciation. Nonnegative income can differ from positive cash flow.'));
}
function Statements({run,m}) {
  return h('section',{id:'statements'},h('h2',null,'Linked statements · Month '+m.month),
    table('statements-table','Three linked statements',['Income','USD','Cash flow','USD','Balance','USD'],[
      ['Revenue',exact(m.revenue),'Operations',exact(m.operations),'Assets',exact(m.assets)],
      ['Expenses',exact(m.expenses),'Investing',exact(-m.capex),'Debt',exact(m.debt)],
      ['Interest + D&A',exact(m.interest+m.depreciation),'Financing',exact(m.funding-m.principal),'Equity',exact(m.equity)],
      ['Net income',exact(m.income),'Closing',exact(m.cash),'Difference',exact(m.assets-m.debt-m.equity)]]),
    h('details',null,h('summary',null,'Revenue by acquisition month'),
      table('cohorts','Revenue by cohort',['Acquired','Revenue'],m.cohort_sales.map((v,i)=>['M'+(i+1),exact(v)]))),
    h('details',null,h('summary',null,'Post-round ownership'),
      h('div',{className:'cap','aria-hidden':true},...['founders','employees','investor'].map(k=>h('span',{key:k,style:{width:run.cap[k]*100+'%'}}))),
      metrics(['founders','employees','investor'].map(k=>[k,percent(run.cap[k])]))));
}

function download(run,other,axis) {
  const fields=['opening','operations','capex','funding','principal','cash','burn','revenue','expenses','interest','depreciation','income','assets','debt','equity','ar','capital','retained','equipment'];
  const headers=['month','customers',...fields.map(k=>k+'_USD'),'anomaly'];
  if(other)headers.push('comparison_'+axis+'_USD','active_minus_comparison_'+axis+'_USD');
  const rows=run.months.map((m,i)=>{
    const r=[m.month,m.customers??'',...fields.map(k=>(m[k]/100).toFixed(2)),m.anomaly];
    if(other) r.push((other[i]/100).toFixed(2),((m[axis]-other[i])/100).toFixed(2));
    return r;
  });
  const csv=[headers,...rows].map(r=>r.join(',')).join('\r\n')+'\r\n';
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
  a.download='runway-'+run.id.slice(0,8)+'.csv';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function Forecast({run,items}){
  const [month,select]=useState(6),[metric,axis]=useState('cash');
  const [comparison,choose]=useState(''),[saved,load]=useState(null),[error,warn]=useState('');
  useEffect(()=>{
    let active=true;
    warn('');
    if(comparison.startsWith('saved:')){
      call('/runs/'+comparison.slice(6)).then(r=>{if(active)load(r)}).catch(e=>{if(active)warn(e.message)});
    }
    return ()=>{active=false};
  },[comparison]);
  const test=comparison.startsWith('stress:')?run.stress[Number(comparison.slice(7))]:null;
  const peer=comparison==='saved:'+saved?.id?saved:null;
  const overlay=test?.cash||peer?.months.map(m=>m[metric]);
  const label=test?test.name:peer?nameOf(peer):'';
  const m=run.months[month-1];
  const low=run.months.reduce((a,b)=>a.cash<=b.cash?a:b);
  function compare(v){
    if(v.startsWith('stress:'))axis('cash');
    choose(v);
  }
  return h('article',null,
    h('nav',{'aria-label':'Forecast sections'},
      ...[['overview','Trend'],['bridge','Cash bridge'],['stress','Stress tests'],['statements','Statements']].map(([k,v])=>h('a',{key:k,href:'#'+k},v))),
    h('section',{id:'overview'},
      h('div',{className:'row'},h('h2',null,nameOf(run)),h('strong',{className:run.exhausted?'flag':''},run.exhausted?'First deficit M'+run.exhausted:'Funded through M24')),
      metrics([['M24 closing cash',usd(run.months.at(-1).cash)],['Cash low · M'+low.month,usd(low.cash)],['Peak deficit',usd(Math.max(0,-low.cash))]]),
      h('div',{className:'controls'},
        h('label',null,'Metric',h('select',{id:'metric',value:metric,onChange:e=>{
          axis(e.target.value);if(test)choose('');
        }},...Object.entries(axes).map(([k,v])=>h('option',{key:k,value:k},v)))),
        h('label',null,'Compare with',h('select',{id:'compare',value:comparison,onChange:e=>compare(e.target.value)},
          h('option',{value:''},'No comparison'),
          run.stress?h('optgroup',{label:'Stress tests · cash only'},...run.stress.map((s,i)=>h('option',{key:i,value:'stress:'+i},s.name))):null,
          h('optgroup',{label:'Saved scenarios'},...items.filter(i=>i.id!==run.id).map(i=>h('option',{key:i.id,value:'saved:'+i.id},i.name+' · '+i.id.slice(0,6)))))),
        h('button',{id:'download',disabled:!!comparison&&!overlay,onClick:()=>download(run,overlay,metric)},'Export CSV ↓')),
      error?h('p',{role:'alert',className:'warning'},error):null,
      comparison&&!overlay&&!error?text('Loading comparison…'):null,
      test?text('Stress assumptions · '+test.new+' new customers/month · '+test.churn+'% churn · '+(test.fundingMonth?'Funding M'+test.fundingMonth:'No funding')):null,
      peer&&peer.model!==run.model?h('p',{className:'warning'},'Comparing different model versions. Differences may reflect methodology.'):null,
      h(Trend,{run,series:metric,other:overlay,label,month,select}),
      text('Monthly values in USD. Cash below zero represents an unmet funding need. The model continues to show the remaining path.')),
    h(Bridge,{m}),h(Stress,{run,compare:comparison,choose:compare}),h(Statements,{run,m}));
}
function App(){
  const [run,set]=useState(null),[items,list]=useState([]),[error,warn]=useState(''),[busy,wait]=useState(true),[msg,notify]=useState('');
  const pending=useRef(null);
  async function execute(fn){
    wait(true);warn('');notify('');
    try{await fn()}catch(e){warn(e.message)}finally{wait(false)}
  }
  async function refresh(){
    const rows=await call('/runs');
    list(rows);
    if(rows.length&&!run)set(await call('/runs/'+rows[0].id));
  }
  useEffect(()=>{execute(refresh)},[]);
  function save(e){
    e.preventDefault();
    const body=Object.fromEntries(new FormData(e.currentTarget));
    for(const key in body)if(key!=='name')body[key]=Number(body[key]);
    body.name=body.name.trim();
    const fingerprint=JSON.stringify(body);
    if(pending.current?.fingerprint!==fingerprint)pending.current={fingerprint,key:crypto.randomUUID().replaceAll('-','')};
    body.key=pending.current.key;
    execute(async()=>{
      const saved=await call('/runs',body);
      set(saved);pending.current=null;notify('Scenario saved.');
      list(await call('/runs'));
    });
  }
  function open(id){execute(async()=>{set(await call('/runs/'+id));notify('Scenario loaded.')})}
  return h('main',null,
    h('header',null,
      h('div',{className:'brand'},h('svg',{width:35,height:35,viewBox:'0 0 36 36','aria-hidden':true},
        h('path',{d:'M7 26h22M8 20l6-7 5 5 9-10m-7 0h7v7',stroke:'currentColor',fill:'none',strokeWidth:2.2,strokeLinejoin:'round'})),'Runway'),
      h('div',{className:'group'},h('span',{className:'label'},'Scenario lab'),h(Theme))),
    h('div',{className:'intro'},h('h1',null,'Operating forecast'),text('Synthetic SaaS company · USD · 24 months'),
      error?h('div',{className:'warning row',role:'alert'},error,h('button',{onClick:()=>execute(refresh)},'Refresh data')):null),
    h('div',{className:'layout'},h('aside',null,h(Assumptions,{run,busy,save,msg}),
      h(Saved,{scenarios:items,active:run?.id,open,busy})),
      run?h(Forecast,{key:run.id,run,items}):h('section',null,h('h2',null,busy?'Loading scenarios…':'Create a forecast'),
        text('Save a synthetic scenario to inspect monthly cash, stress paths, ownership and linked statements.'))),
    h('footer',null,'Educational model · Monthly balances omit taxes, defaults, options and additional funding rounds.'));
}
ReactDOM.createRoot(document.getElementById('root')).render(h(App));

