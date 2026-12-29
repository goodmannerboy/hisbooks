# -*- coding: utf-8 -*-
"""종이(class-paper.js) 겹침 · 넘침 검사 — 시험지 · 정답지 · 외우는 유인물 · 접는 복습지.
글자마다 실제 자리를 재서 종이 밖으로 나간 것, 서로 겹친 것, 답 줄과 겹친 것, 빠진 번호를 찾는다.
문항 1~420 · 아주 긴 뜻과 문장 · 세로와 가로 · 모든 조절의 끝값. 끝에 인쇄 PDF 의 쪽 수 · A4 크기 · 빈 쪽도 본다.
쓰는 법: python _check/class_sp_paper_fit.py [n1 n2 n3 n4 x s1 s2 s3 m1 m2 m3 tv tv2 tve ts tsb tm pdf] (안 적으면 모두 · 3분쯤)
견본 글은 모두 직접 쓴 것."""
import sys, time
from class_serve import Serve, ORIGIN, out as outp
sys.stdout.reconfigure(encoding='utf-8')
VOC = [x.split('=') for x in """derive=비롯되다|collapse=무너지다|dramatic=극적인|inevitable=피할 수 없는|apologize=사과하다|attach=붙이다|finite=유한한|behavior=행동|disease=질병|gradual=점진적인|appropriate=알맞은|extend=늘리다, 뻗다|constant=끊임없는|ancient=고대의|aware=알고 있는|enable=할 수 있게 하다|element=요소|assume=가정하다|convey=전달하다|barrier=장벽|fragile=깨지기 쉬운|embrace=받아들이다, 껴안다|approve=찬성하다, 승인하다|funeral=장례식|capacity=용량, 능력|content=내용, 만족하는|impose=부과하다|imply=암시하다|native=토박이의|arise=생기다, 일어나다|gesture=몸짓|grant=주다, 허락하다|duty=의무|apparent=분명한|contemporary=현대의|anxious=불안해하는|frustrate=좌절시키다|celebrate=기념하다|decorate=꾸미다|minor=사소한|cite=인용하다|float=떠다니다|calculate=계산하다|general=일반적인|delicate=섬세한|fulfill=이행하다|instance=사례|concentrate=집중하다|benefit=이익|govern=다스리다|labor=노동|include=포함하다|concrete=구체적인|distinct=뚜렷한|belief=믿음|forecast=예측하다|aspect=측면|fundamental=근본적인|medical=의료의|imagine=상상하다|consequence=결과|expert=전문가|install=설치하다|fertile=비옥한|emerge=나타나다|demonstrate=보여 주다, 증명하다|eventually=결국|maintain=유지하다|equal=동등한|discourage=낙담시키다|definite=확실한|correct=바로잡다, 옳은|judge=판단하다|convince=설득하다|author=작가|generous=너그러운|justify=정당화하다|fascinate=마음을 사로잡다|experiment=실험|device=장치|ensure=보장하다|decline=줄어들다|humble=겸손한|notice=알아차리다|lack=부족하다|extreme=극단적인|legal=법률의|community=공동체|initial=처음의|obey=따르다|expect=기대하다|eliminate=없애다|announce=발표하다|attitude=태도|literacy=읽고 쓰는 능력|generate=만들어 내다|insult=모욕하다|develop=발달시키다|diminish=줄어들다|handle=다루다""".split('|')]
SYN = [x.split('=') for x in """{It was not until} the lights went out {that} we noticed how bright the stars were.=불이 꺼지고 나서야 우리는 별이 얼마나 밝은지 알아차렸다.
{The harder} we try to fall asleep, {the more awake} we usually become.=잠들려고 애쓸수록 우리는 대개 더 또렷이 깨어난다.
{What matters most} is how you respond when things do not go as planned.=가장 중요한 것은 일이 계획대로 되지 않을 때 어떻게 대응하느냐이다.
{Not only does} reading calm the mind, {but it also} widens the way we see the world.=독서는 마음을 가라앉힐 뿐 아니라 세상을 보는 눈도 넓혀 준다.
The old bridge was {so} narrow {that} only one person could cross it at a time.=그 오래된 다리는 너무 좁아서 한 번에 한 사람만 건널 수 있었다.
{Had I known} the answer earlier, I {would have raised} my hand without hesitation.=답을 더 일찍 알았더라면 나는 망설임 없이 손을 들었을 것이다.
She {made it a rule to} write down three things she had learned each day.=그녀는 날마다 배운 것 세 가지를 적는 것을 규칙으로 삼았다.
He lowered his voice {as if he were} sharing a secret that no one else should hear.=그는 아무도 들으면 안 되는 비밀을 나누는 것처럼 목소리를 낮췄다.
{No matter how} busy you are, take a few minutes to look back on your day.=아무리 바쁘더라도 몇 분을 내어 하루를 돌아보아라.
The scientist {spent years collecting} samples that others had thrown away as useless.=그 과학자는 남들이 쓸모없다며 버린 표본을 모으는 데 여러 해를 보냈다.
{There is no use worrying} about a test that is already over.=이미 끝난 시험을 걱정해 봐야 소용없다.
Children learn {not by} being told what is right {but by} watching what adults do.=아이들은 무엇이 옳은지 들어서가 아니라 어른들이 하는 것을 보면서 배운다.
{It is} the small choices we repeat every day {that} shape who we become.=우리가 어떤 사람이 되는지를 만드는 것은 바로 날마다 되풀이하는 작은 선택이다.
People who sleep well are {more likely to} remember what they studied the night before.=잠을 잘 자는 사람은 전날 밤에 공부한 것을 기억할 가능성이 더 크다.
He walked away slowly, {with his hands folded} behind his back.=그는 뒷짐을 진 채 천천히 걸어갔다.
{Without} the help of her neighbors, she {could not have opened} the small library.=이웃들의 도움이 없었다면 그녀는 그 작은 도서관을 열지 못했을 것이다.
The map {turned out to be} wrong, which made our trip far more exciting.=지도가 틀린 것으로 드러났는데, 그 덕분에 우리 여행은 훨씬 더 신났다.
{Rarely do we stop} to ask why we believe what we believe.=우리는 왜 그렇게 믿는지 멈추어 묻는 일이 거의 없다.
The teacher {had} each student {read} the poem aloud before explaining its meaning.=선생님은 그 시의 뜻을 설명하기 전에 학생마다 소리 내어 읽게 했다.
A habit is {hard to break} because it no longer needs our attention.=습관은 더 이상 우리의 주의가 필요하지 않기 때문에 고치기 어렵다.
{Instead of giving up}, the team {kept changing} one small thing at a time.=그 팀은 포기하는 대신 한 번에 하나씩 작은 것을 계속 바꾸었다.
{Whether} we succeed {or not} depends on how we treat our first failure.=우리가 성공하느냐 마느냐는 첫 실패를 어떻게 다루느냐에 달려 있다.
The letter {reminded me of} the summer when my grandfather taught me to swim.=그 편지는 할아버지가 나에게 수영을 가르쳐 주시던 여름을 떠올리게 했다.
We {would rather} wait in the rain {than} leave without saying goodbye.=우리는 작별 인사도 없이 떠나느니 차라리 빗속에서 기다리겠다.""".split('\n')]
GRAM = [('She ( go / goes ) to the library every Friday.', 'goes', '주어가 3인칭 단수라서 동사에 -es를 붙여요.'),
 ('The book [write] by my aunt was on the shelf.', 'written', '책은 쓰이는 것이라 과거분사로 꾸며요.'),
 ('I am looking forward to ( see / seeing ) you again.', 'seeing', 'look forward to의 to는 전치사라 뒤에 동명사가 와요.'),
 ('He asked me where [did I live].', 'I lived', '간접의문문은 의문사, 주어, 동사 차례예요.'),
 ('The number of students who walk to school ( is / are ) growing slowly in our town, and most of them live nearby.', 'is', '주어의 중심은 the number라서 단수예요.'),
 ('Tall as he was, he could not ( reach / reach to / be reaching ) the top shelf.', 'reach', ''),
 ('[Finish] his homework, he went out to play.', 'Having finished', '숙제를 끝낸 일이 먼저라 완료 분사구문을 써요.'),
 ('This is the house in ( which / that ) I was born.', 'which', '전치사 바로 뒤에는 that을 쓰지 않아요.')]
GEN = """
const mkv=a=>a.map(([w,m],i)=>({k:'k'+i,w,m}));
const mkg=(a,f)=>{const it=a.map(([e,t],i)=>({k:'g'+i,e:e.replace(/[{}]/g,''),b:e,t}));if(f==='blank'){const q=Lec.setPrint({kind:'gu',items:it},'blank',{shuffle:false,rnd:HisPaper.seeded('x')}).q;it.forEach((x,i)=>x.ws=q[i].words)}return it};
const mkr=a=>a.map(([s,a2,x],i)=>({k:'r'+i,s,a:a2,x}));
const HH=(t,r,c)=>({book:'고1 A반',rest:r,title:t,code:c||'K7QM',named:true});
"""
JS = r"""
(()=>{
const box=document.createElement('div');box.style.cssText='position:absolute;left:0;top:0';document.body.appendChild(box);
const st=document.createElement('style');st.textContent='text{white-space:pre;font-kerning:normal}svg{display:block}';document.head.appendChild(st);
window.seen=0;window.out=[];window.small=[];
window.chk=(tag,svg)=>{seen++;box.innerHTML=svg;const s=box.firstChild,vb=s.viewBox.baseVal,W=vb.width,H=vb.height;s.style.width=W+'px';s.style.height=H+'px';
 const T=[...s.querySelectorAll('text')].filter(t=>t.textContent.trim()).map(t=>{const z=+t.getAttribute('font-size'),tr=t.getAttribute('transform');let k=1,x,y;const w=t.getComputedTextLength();
   if(tr){const m=tr.match(/translate\(([-\d.]+),([-\d.]+)\) scale\(([\d.]+)/);x=+m[1];y=+m[2];k=+m[3]}else{x=+t.getAttribute('x');y=+t.getAttribute('y')}
   const a=t.getAttribute('text-anchor'),v=w*k;if(a==='end')x-=v;if(a==='middle')x-=v/2;return{s:t.textContent,x1:x,x2:x+v,y,z,k}});
 const D=[...s.querySelectorAll('path[stroke-dasharray="0 1.56"]')].map(p=>{const m=p.getAttribute('d').match(/M([-\d.]+) ([-\d.]+)H([-\d.]+)/);return{x1:+m[1],x2:+m[3],y:+m[2]}});
 const bad=[],ML=39.4;
 for(const t of T){if(!(t.x1>=ML-1.2&&t.x2<=W-ML+.3&&t.y<=H-14.6&&t.y>=20)||!isFinite(t.z)||t.z<=0)bad.push('밖 '+t.s.slice(0,30)+' '+t.x1.toFixed(1)+'~'+t.x2.toFixed(1)+' y'+t.y.toFixed(1))}
 for(const d of D){if(!(d.x1>=ML&&d.x2<=W-ML+.3&&d.y<H-28&&d.x2-d.x1>20))bad.push('줄 '+d.x1.toFixed(1)+'~'+d.x2.toFixed(1)+' y'+d.y.toFixed(1))}
 T.sort((a,b)=>a.y-b.y||a.x1-b.x1);
 for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length&&T[j].y-T[i].y<18;j++){const a=T[i],b=T[j];const ox=Math.min(a.x2,b.x2)-Math.max(a.x1,b.x1),dy=b.y-a.y;if(ox>.5&&dy<b.z*.8)bad.push('겹침 '+a.s.slice(0,24)+' | '+b.s.slice(0,24)+' '+ox.toFixed(1)+' '+dy.toFixed(1)+' z'+b.z)}
 for(const d of D)for(const t of T){const ox=Math.min(d.x2,t.x2)-Math.max(d.x1,t.x1);if(ox>.8&&d.y>t.y-t.z*.62&&d.y<t.y+.4)bad.push('줄과 글자 '+t.s.slice(0,24)+' '+ox.toFixed(1)+' '+(d.y-t.y).toFixed(1))}
 const bottom=Math.max(0,...T.filter(t=>t.y<H-30).map(t=>t.y),...D.map(d=>d.y));if(bottom>H-33)bad.push('아래 '+bottom.toFixed(1));
 if(bad.length)out.push([tag,bad.length,bad.slice(0,3)]);
 const B=T.filter(t=>t.y>76&&t.y<H-30&&!/^\d+$/.test(t.s));if(B.length){const m=B.reduce((p,t)=>t.z<p.z?t:p);small.push([+m.z.toFixed(2),tag,m.s.slice(0,30),B.filter(t=>t.z<6.5).length+'/'+B.length])}
 return bad.length};
window.full=(tag,o)=>{const a=[];for(const type of o.types){const q=Object.assign({},o,{type});const J=HisPaper.job(q);if(!J){out.push([tag+type,1,['없음']]);continue}
   if(!(J.n>0&&J.n<400&&J.n===Math.floor(J.n)))out.push([tag+type,1,['쪽수 '+J.n]]);let cnt=0;
   for(let i=1;i<=J.n;i++){const s=HisPaper.named(J.page(i),'김하늘');if(/NaN|undefined|Infinity|\u0001/.test(s))out.push([tag+type,1,['이상한 값 '+i]]);chk(tag+type+' '+i+'/'+J.n,s);cnt+=(s.match(/text-anchor="end">\d+</g)||[]).length-1}
   const N=o.parts.reduce((v,p)=>v+(type==='fold'&&p.kd!=='voc'?0:p.items.length),0);if(cnt!==N&&!(type==='hand'&&o.parts.length>1&&cnt===N))out.push([tag+type,1,['번호 개수 '+cnt+' / '+N]]);a.push(J.n)}return a};
window.P=(kd,f,items)=>({kd,f,items});
const LW='internationalization of environmental responsibility and accountability across several generations now',LM='어떤 일을 끝까지 책임지고 해내다, 맡은 일을 다하다, 오랫동안 이어 온 약속이나 다짐을 지키다, 남이 보지 않아도 정해진 차례와 규칙을 그대로 따르다, 처음에 품은 마음을 잃지 않고 꾸준히 이어 가다, 여러 사람 앞에서 한 말을 행동으로 보여 주다, 뒤로 미루지 않고 그날 할 일을 그날 마치다, 힘들어도 멈추지 않고 한 걸음씩 나아가다';
const LE=('The people who had been waiting patiently outside the small theater since early morning were finally told that '.repeat(4)).slice(0,296).replace(/\s+\S*$/,'')+'.',LK=('이른 아침부터 작은 극장 밖에서 참을성 있게 기다리던 사람들은 마침내 문이 열린다는 말을 듣고 서로를 보며 웃었다 '.repeat(6)).slice(0,298).trim();
window.rep=(a,n)=>Array.from({length:n},(_,i)=>a[i%a.length]);
const g2=(a,f)=>mkg(a.map(x=>[x[0],x[1]]),f);
window.set={voc:n=>mkv(rep(V,n)),vocL:n=>mkv(rep(V,n).map(([w,m],i)=>i%7===3?[LW.slice(0,40+i%60),LM.slice(0,60+i*13%140)]:i%3===0?['take advantage of something',m+', '+m]:[w,m])),vocX:n=>mkv(rep(V,n).map(()=>[LW.slice(0,100),LM.slice(0,200)])),
 gu:(n,f)=>g2(rep(S,n),f),guL:(n,f)=>g2(rep(S,n).map((x,i)=>i%5===2?[LE,LK]:x),f),guX:(n,f)=>g2(rep(S,n).map(()=>[LE,LK]),f),
 gram:n=>mkr(rep(G,n)),gramL:n=>mkr(rep(G,n).map((x,i)=>i%4===1?[LE.slice(0,150)+' ( '+LE.slice(0,40)+' / '+LE.slice(4,60)+' ) '+LE.slice(0,40),LE.slice(0,40).trim(),LK]:i%4===2?['['+LE.slice(0,90)+'] '+LE.slice(0,190),LE.slice(0,100),LK.slice(0,70)]:x))};
})()
"""
RUN = {}
RUN['n'] = """(part)=>{const [a,b]=part;for(const land of[0,1])for(const n of[1,2,3,5,7,12,24,40,59,60,61,99,100,119,120,121,200,210,211,300,420].slice(a,b)){const h=HH('고1 11월 모의고사 어휘','뜻 쓰기 · '+n+'개부터 통과');
 for(const f of['ko','en','mix'])full(`voc ${f} ${n} ${land} `,{types:f==='ko'?['test','key','hand','fold']:['test','key'],parts:[P('voc',f,set.voc(n))],st:{land},h});
 full(`vocL ko ${n} ${land} `,{types:['test','key','hand','fold'],parts:[P('voc','ko',set.vocL(n))],st:{land},h});full(`vocL en ${n} ${land} `,{types:['test','key'],parts:[P('voc','en',set.vocL(n))],st:{land},h})}return 1}"""
RUN['x'] = """(part)=>{for(const land of[0,1]){const h=HH('아주 긴 제목이 들어가도 시험지의 이름 칸을 넘지 않아야 하는 확인 시험','구문 영어로 쓰기 · 38개부터 통과 · A형');
 for(const n of[1,20,60])for(const f of['ko','en'])full(`vocX ${f} ${n} ${land} `,{types:['test','key','hand','fold'],parts:[P('voc',f,set.vocX(n))],st:{land},h});
 for(const n of[1,9])for(const f of['write','mean','blank','scr'])full(`guX ${f} ${n} ${land} `,{types:['test','key','hand'],parts:[P('gu',f,set.guX(n,f))],st:{land},h})}return 1}"""
RUN['s'] = """(part)=>{for(const land of[0,1])for(const n of part){const h=HH('고1 11월 모의고사 구문','영어로 쓰기');for(const f of['write','mean','blank','scr'])for(const L of['gu','guL'])full(`${L} ${f} ${n} ${land} `,{types:['test','key'].concat(f==='write'?['hand']:[]),parts:[P('gu',f,set[L](n,f))],st:{land},h});
 for(const L of['gram','gramL'])full(`${L} ${n} ${land} `,{types:['test','key','hand'],parts:[P('gram','',set[L](n))],st:{land},h})}return 1}"""
RUN['m'] = """(part)=>{for(const land of[0,1])for(const [v,g,r] of part)for(const L of['','L'])for(const f of['ko','en','mix'])for(const f2 of['write','mean','blank','scr']){if(f==='mix'&&f2!=='scr')continue;const h=HH('고1 A반 시험','42문항 · 38개부터 통과');const parts=[];if(v)parts.push(P('voc',f,set['voc'+L](v)));if(g)parts.push(P('gu',f2,set['gu'+L](g,f2)));if(r)parts.push(P('gram','',set['gram'+L](r)));
 full(`mix${L} ${v}/${g}/${r} ${f} ${f2} ${land} `,{types:['test','key'].concat(f==='ko'&&f2==='write'?['hand']:[]),parts,st:{land},h})}return 1}"""
# 조절: 줄마다 끝까지 늘리고 줄이고, 고르기는 하나씩
RUN['t'] = """(part)=>{const [name,mk]=part;const parts=eval(mk);const h=HH('고1 A반 시험','42문항 · 38개부터 통과');for(const type of part[2])for(const land of[0,1]){const O=()=>({type,parts,st:{land},h});
 const both=(tag,o)=>full(tag,Object.assign({types:type==='test'?['test','key']:[type]},o));
 let o=O(),t=HisPaper.tune(o);t.ch.forEach(c=>{const q=O();if(c.p)q.st.p=c.p;const J=HisPaper.job(q);if(J.n!==c.n)out.push([name+land,1,['쪽수 고르기 '+c.n+' → '+J.n]]);both(`${name} ${type} ${land} ${c.n}쪽 `,q)});
 t.rows.forEach((r,i)=>{if(r.id==='land')return;if(r.seg){r.seg.forEach(x=>{const q=O();HisPaper.tune(q).rows[i].set(x[0]);both(`${name} ${type} ${land} ${r.lab} ${x[1]} `,q);
    for(const d of['dn','up']){const z=JSON.parse(JSON.stringify(q.st)),w=Object.assign(O(),{st:z});for(let k=0;k<30;k++){const R=HisPaper.tune(w).rows.filter(y=>y.id==='f')[0];if(!R||!R[d])break;R[d]()}both(`${name} ${type} ${land} ${r.lab} ${x[1]} 글자 ${d} `,w)}});return}
  for(const d of['dn','up'])for(const m of[1,60]){const q=O();let k=0;for(;k<m;k++){const R=HisPaper.tune(q).rows.filter(y=>y.id===r.id)[0];if(!R||!R[d])break;R[d]()}both(`${name} ${type} ${land} ${r.lab} ${d}${k} `,q)}})}return 1}"""
JOBS = {
 'n1': ('n', [0, 11]), 'n2': ('n', [11, 16]), 'n3': ('n', [16, 19]), 'n4': ('n', [19, 21]), 'x': ('x', 0), 's1': ('s', [1, 3, 6, 11, 12, 13]), 's2': ('s', [24, 25, 50]), 's3': ('s', [120]),
 'm1': ('m', [[24, 4, 8], [10, 3, 0], [0, 5, 10], [30, 0, 10]]), 'm2': ('m', [[60, 12, 20], [120, 10, 15]]), 'm3': ('m', [[300, 50, 50]]),
 'tv': ('t', ['어휘100', "[P('voc','ko',set.voc(100))]", ['test', 'hand', 'fold']]), 'tv2': ('t', ['어휘420', "[P('voc','ko',set.voc(420))]", ['test', 'hand']]), 'tve': ('t', ['어휘영어', "[P('voc','en',set.vocL(80))]", ['test']]),
 'ts': ('t', ['구문24', "[P('gu','write',set.gu(24,'write'))]", ['test', 'hand']]), 'tsb': ('t', ['구문어순', "[P('gu','scr',set.guL(14,'scr'))]", ['test']]), 'tm': ('t', ['여럿', "[P('voc','ko',set.voc(24)),P('gu','write',set.gu(5,'write')),P('gram','',set.gram(9))]", ['test']]),
}


PDF = """()=>{const h=HH('고1 A반 시험','42문항'),a=[];const add=(o,names)=>{const J=HisPaper.job(o);names.forEach(n=>{for(let i=1;i<=J.n;i++)a.push({svg:HisPaper.named(J.page(i),n),land:o.st.land});if(J.n%2)a.push({svg:'',land:o.st.land})});return J.n};
 add({type:'test',parts:[P('voc','ko',set.voc(24)),P('gu','write',set.gu(4,'write')),P('gram','',set.gram(9))],st:{},h},['김하늘','이바다']);
 add({type:'key',parts:[P('voc','ko',set.voc(100))],st:{land:1},h},['']);add({type:'hand',parts:[P('voc','ko',set.voc(300))],st:{},h},['']);
 return [HisPaper.doc(a,'시험'),a.map(x=>[x.svg?1:0,x.land?1:0])]}"""


def page(p):
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1280, 'height': 900}); g.errs = []; g.on('pageerror', lambda e: g.errs.append(str(e)[:400]))
    g.route('**/__paper.html', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body='<!doctype html><meta charset="utf-8"><title>t</title><body></body>'))
    g.goto(ORIGIN + '/__paper.html'); g.add_script_tag(url='/class-api.js'); g.add_script_tag(url='/class-paper.js')
    g.evaluate("([V,S,G])=>{window.V=V;window.S=S;window.G=G;return HisPaper.ready().then(()=>1)}", [VOC, SYN, GRAM]); g.add_script_tag(content=GEN); g.evaluate(JS); return b, g


def pdf(b, g):
    import fitz
    html, want = g.evaluate(PDF); q = b.new_page(); q.goto(ORIGIN + '/__none'); q.set_content(html); q.evaluate('()=>document.fonts.ready.then(()=>1)'); f = outp('paper.pdf')
    q.pdf(path=f, prefer_css_page_size=True, print_background=True); q.close(); d = fitz.open(f); bad = []
    if d.page_count != len(want): bad.append('쪽 수 %d / %d' % (d.page_count, len(want)))
    for i, (full, land) in enumerate(want[:d.page_count]):
        w, h = d[i].rect.width, d[i].rect.height; W, H = (841.89, 595.28) if land else (595.28, 841.89)
        if abs(w - W) > 1 or abs(h - H) > 1: bad.append('%d쪽 크기 %.1f×%.1f' % (i + 1, w, h))
        if bool(d[i].get_text().strip()) != bool(full): bad.append('%d쪽 %s' % (i + 1, '비었음' if full else '비어야 함'))
    print('## pdf 쪽', d.page_count, '걸린 것', len(bad), bad[:5]); return len(bad)


def main(names):
    from playwright.sync_api import sync_playwright
    n = seen = 0
    with Serve(), sync_playwright() as p:
        b, g = page(p)
        for a in names or list(JOBS) + ['pdf']:
            if a == 'pdf': n += pdf(b, g); continue
            t = time.time(); k, v = JOBS[a]; g.evaluate('()=>{seen=0;out=[];small=[]}'); g.evaluate(RUN[k], v); r = g.evaluate('()=>[seen,out.length,out.slice(0,8)]')
            print('##', a, '본 종이', r[0], '걸린 것', r[1], round(time.time() - t, 1), '초'); n += r[1]; seen += r[0]
            for x in r[2]: print('   걸림', x)
        n += len(g.errs)
        for e in g.errs: print('   오류', e)
        b.close()
    print('종이', seen, '쪽 · 걸린 것', n); return n


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
