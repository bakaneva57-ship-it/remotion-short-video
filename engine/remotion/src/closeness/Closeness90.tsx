// 90-секундный аниматик авторского эссе: условные ситуации и редакторские карточки источников.
import React from 'react';
import {AbsoluteFill, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const gold = '#e7be66';
const cream = '#f0eee5';
const muted = '#aaa99d';
const blue = '#8dafa9';
const font = 'ClosenessBody, sans-serif';

export const CLOSENESS_SCENES = [
  {from:0,to:4.783,kind:'choice',label:'ПЕРВЫЙ ВЫБОР',title:'КТО ГОТОВ\nК ОТНОШЕНИЯМ?',voice:'Посмотри на этих двоих. Кто из них готов к отношениям?'},
  {from:4.783,to:9.566,kind:'career',label:'ВАРИАНТ А',title:'СНАЧАЛА\nВСТАНУ НА НОГИ',voice:'Первый говорит: «Сначала построю карьеру. Будут деньги — будет семья».'},
  {from:9.566,to:14.827,kind:'warm',label:'ВАРИАНТ Б',title:'Я ХОЧУ\nБЫТЬ С ТОБОЙ',voice:'Второй: «Мне не нужно ждать успеха. Я хочу быть с тобой».'},
  {from:14.827,to:19.218,kind:'choice',label:'ЗАПОМНИ СВОЙ ВЫБОР',title:'А ИЛИ Б?',voice:'Кого выбираешь? Пока запомни ответ.'},
  {from:19.218,to:26.392,kind:'honest',label:'ДОБАВИМ КОНТЕКСТ',title:'«Я НЕ ГОТОВ.\nНЕ ПРОШУ ЖДАТЬ»',voice:'А теперь деталь. Первый честно сказал, что сейчас не готов, и не просит его ждать.'},
  {from:26.392,to:34.044,kind:'chat',label:'А ЧТО ЗА СЛОВАМИ?',title:'«ДАВАЙ НИЧЕГО\nНЕ УСЛОЖНЯТЬ»',voice:'Второй уже получает твоё тепло, но на вопрос «Что между нами?» отвечает: «Давай ничего не усложнять».'},
  {from:34.044,to:38.827,kind:'question',label:'ОДНОЙ ФРАЗЫ НЕДОСТАТОЧНО',title:'БУДУЩЕЕ\nМЫ НЕ ЗНАЕМ',voice:'Я не знаю, кто из них когда-нибудь станет хорошим партнёром.'},
  {from:38.827,to:45.044,kind:'balance',label:'АВТОРСКАЯ МЫСЛЬ',title:'ПОЛУЧАТЬ ТЕПЛО.\nДЕРЖАТЬ СЛОВО.',voice:'Но вижу: желание получать близость ещё не означает готовность отвечать за свои слова.'},
  {from:45.044,to:54.609,kind:'research',label:'ПРОВЕРИМ ИССЛЕДОВАНИЕ',title:'ДЕНЬГИ — НЕ ВСЕГДА\nОТГОВОРКА',voice:'При этом деньги — не всегда отговорка. В двух исследованиях более высокий доход был связан с большей готовностью начать отношения.'},
  {from:54.609,to:57.957,kind:'sample',label:'PEETZ ET AL. · JOURNAL OF MARRIAGE AND FAMILY',title:'И У МУЖЧИН.\nИ У ЖЕНЩИН.',voice:'Причём и у мужчин, и у женщин.'},
  {from:57.957,to:63.218,kind:'limit',label:'ГРАНИЦА ВЫВОДА',title:'А УМЕНИЕ\nСЛЫШАТЬ ДРУГОГО?',voice:'Но это исследование не говорит, научатся ли они слышать друг друга.'},
  {from:63.218,to:68.001,kind:'agreement',label:'ЧЕГО Я ЖДУ ОТ ОТНОШЕНИЙ',title:'ЧЕСТНО\nПОГОВОРИТЬ',voice:'Вот чего я жду от отношений: честного разговора. Конкретных договорённостей.'},
  {from:68.001,to:73.74,kind:'calendar',label:'НЕ БЕСКОНЕЧНОЕ «ПОТОМ»',title:'ДОГОВОРИТЬСЯ.\nВЕРНУТЬСЯ К РАЗГОВОРУ.',voice:'Если трудно — попробовать что-то изменить и договориться, когда вернуться к разговору.'},
  {from:73.74,to:76.131,kind:'respect',label:'УВАЖЕНИЕ В ДЕЙСТВИЯХ',title:'ТВОЁ ВРЕМЯ.\nТВОИ ЧУВСТВА.',voice:'Уважать время и чувства другого.'},
  {from:76.131,to:80.435,kind:'faith',label:'МОЯ ХРИСТИАНСКАЯ ПОЗИЦИЯ',title:'ОБЕЩАНИЕ —\nСЕРЬЁЗНАЯ ВЕЩЬ',voice:'Для меня, как для христианки, обещание — серьёзная вещь.'},
  {from:80.435,to:84.261,kind:'alone',label:'ВОПРОС О ВЗАИМНОСТИ',title:'А ЕСЛИ ВЫБИРАЕШЬ\nТОЛЬКО ТЫ?',voice:'Но что делать, если выбираешь отношения только ты?'},
  {from:84.261,to:90,kind:'ai',label:'ДАЛЬШЕ — ЧЕЛОВЕК И НЕЙРОСЕТЬ',title:'А НЕЙРОСЕТЬ\nВЫСЛУШАЕТ СЕЙЧАС.',voice:'И зачем вообще рисковать близостью, когда нейросеть может выслушать тебя прямо сейчас?'},
] as const;
type Scene = (typeof CLOSENESS_SCENES)[number];

const Person: React.FC<{x:number;y:number;color:string;opacity?:number}> = ({x,y,color,opacity=1}) => <g opacity={opacity} stroke={color} strokeWidth="3" fill="none"><circle cx={x} cy={y} r="35"/><path d={`M ${x-65} ${y+150} v-42 a65 65 0 0 1 130 0 v42`}/></g>;

const Diagram: React.FC<{kind:string}> = ({kind}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = interpolate(frame,[0,0.8*fps],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const line = {stroke:gold,strokeWidth:3,fill:'none'};
  if (kind==='choice') return <div style={{display:'flex',gap:24,width:700}}>{['А','Б'].map((a,i)=><div key={a} style={{width:330,height:370,border:`1px solid ${i?blue:gold}`,background:i?'#172624':'#272316',padding:30,boxSizing:'border-box',translate:`0 ${30*(1-p)}px`}}><div style={{fontSize:88,color:i?blue:gold,fontFamily:'ClosenessTitle'}}>{a}</div><div style={{fontSize:32,lineHeight:1.5,marginTop:35}}>{i?<>«Хочу быть<br/>с тобой»</>:<>«Сначала<br/>карьера»</>}</div></div>)}</div>;
  if (kind==='research'||kind==='sample') return <div style={{width:680,border:'1px solid #61563a',padding:40,background:'#211f18'}}><div style={{fontSize:22,letterSpacing:3,color:gold}}>ДВА ПРОДОЛЬНЫХ ИССЛЕДОВАНИЯ</div><div style={{fontFamily:'ClosenessTitle',fontSize:112,color:gold,margin:'12px 0'}}>638 <span style={{fontSize:48,color:muted}}>+</span> 4 179</div><div style={{fontSize:30}}>участников в двух выборках</div><div style={{marginTop:36,paddingTop:24,borderTop:'1px solid #61563a',fontSize:24,color:muted,lineHeight:1.6}}>Доход связан с готовностью<br/>начать отношения.<br/>Связь ≠ доказанная причина.</div></div>;
  if(kind==='chat'||kind==='ai') return <div style={{width:680}}><div style={{padding:'24px 30px',border:'1px solid #7b8178',marginBottom:26,marginRight:100,fontSize:32}}>Что между нами?</div><div style={{padding:'30px',marginLeft:70,background:kind==='ai'?'#233431':'#30291c',border:`1px solid ${kind==='ai'?blue:gold}`,fontSize:36,lineHeight:1.5}}>{kind==='ai'?<>Расскажи.<span style={{display:'inline-block',marginLeft:8,width:13,height:34,background:blue,opacity:Math.floor(frame/15)%2?0.3:1}}/></>:<>Давай ничего<br/>не усложнять.</>}</div><div style={{color:muted,fontSize:21,marginTop:24}}>УСЛОВНЫЙ ДИАЛОГ</div></div>;
  if(kind==='agreement'||kind==='calendar'||kind==='respect') return <div style={{width:680,borderTop:`2px solid ${gold}`}}>{['Что мы меняем?','Что делает каждый?','Когда снова говорим?'].map((t,i)=><div key={t} style={{display:'flex',gap:24,padding:'28px 0',borderBottom:'1px solid #45463c',opacity:interpolate(frame,[i*8,i*8+12],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})}}><span style={{color:gold,fontSize:30}}>0{i+1}</span><span style={{fontSize:32}}>{t}</span></div>)}</div>;
  if(kind==='career') return <svg width="700" height="430" viewBox="0 0 700 430"><path d="M40 370H660" stroke="#626457"/>{[90,160,230,300].map((h,i)=><rect key={h} x={75+i*140} y={370-h*p} width="75" height={h*p} fill={i===3?gold:'#4b4b3b'}/>)}<text x="65" y="420" fill={muted} fontSize="24" fontFamily={font}>РАБОТА</text><text x="480" y="420" fill={gold} fontSize="24" fontFamily={font}>ПОТОМ — СЕМЬЯ?</text></svg>;
  if(kind==='faith') return <div style={{width:660,borderLeft:`3px solid ${gold}`,paddingLeft:40}}><div style={{fontFamily:'ClosenessTitle',fontSize:82,lineHeight:1.08,color:gold}}>«ЖЕНА\nЗАВЕТА ТВОЕГО»</div><div style={{marginTop:36,fontSize:28}}>Малахия 2:14</div><div style={{marginTop:18,fontSize:23,color:muted}}>БИБЛЕЙСКИЙ КОНТЕКСТ</div></div>;
  if(kind==='question'||kind==='limit') return <div style={{width:680,textAlign:'center'}}><div style={{fontFamily:'ClosenessTitle',fontSize:300,color:gold,lineHeight:1}}>?</div><div style={{fontSize:28,color:muted}}>{kind==='limit'?'Это исследование не измеряло близость.':'По одной реплике не предскажешь отношения.'}</div></div>;
  return <svg width="700" height="430" viewBox="0 0 700 430"><Person x={150} y={120} color={gold}/><Person x={550} y={120} color={blue} opacity={kind==='alone'?0.18:1}/><path d="M235 190H465" {...line} strokeDasharray="10 12" strokeDashoffset={-frame*0.4}/>{kind==='balance'?<><path d="M235 210H465" stroke={blue} strokeWidth="3"/><text x="350" y="345" fill={cream} textAnchor="middle" fontSize="30" fontFamily={font}>УЧАСТИЕ В ОБЕ СТОРОНЫ</text></>:<text x="350" y="345" fill={muted} textAnchor="middle" fontSize="30" fontFamily={font}>{kind==='honest'?'ЧЕСТНОСТЬ О НАМЕРЕНИЯХ':kind==='alone'?'ОДНОГО РЕШЕНИЯ НЕДОСТАТОЧНО':'СЛОВА → ПОСТУПКИ'}</text>}</svg>;
};

const SceneView:React.FC<{scene:Scene}> = ({scene}) => {
  const f=useCurrentFrame(); const {fps}=useVideoConfig();
  const isExample=['choice','career','warm','honest','chat'].includes(scene.kind);
  return <AbsoluteFill style={{padding:'160px 110px 230px',boxSizing:'border-box',opacity:interpolate(f,[0,0.18*fps],[0,1],{extrapolateRight:'clamp'})}}>
    <div style={{fontSize:24,letterSpacing:4,color:gold,marginBottom:38}}>{scene.label}</div>
    <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:65,height:440}}>
      <div style={{fontFamily:'ClosenessTitle',fontSize:scene.kind==='calendar'?91:110,lineHeight:1.06,whiteSpace:'pre-line',width:865,flexShrink:0,translate:`0 ${interpolate(f,[0,0.6*fps],[22,0],{extrapolateRight:'clamp'})}px`}}>{scene.title}</div>
      <Diagram kind={scene.kind}/>
    </div>
    <div style={{position:'absolute',bottom:190,left:110,color:muted,fontSize:22,letterSpacing:2}}>{isExample?'УСЛОВНЫЕ СИТУАЦИИ · НЕ РЕАЛЬНЫЕ БИОГРАФИИ':scene.kind==='research'||scene.kind==='sample'?'PEETZ ET AL. · DOI: 10.1111/jomf.70000 · РЕДАКТОРСКИЙ ПЕРЕСКАЗ':scene.kind==='faith'?'МАЛАХИЯ 2:14 · СИНОДАЛЬНЫЙ ПЕРЕВОД':'СОСЕДИ НА ОДНОЙ ПЛАНЕТЕ'}</div>
    <div style={{position:'absolute',left:110,right:110,bottom:48,borderTop:'1px solid #424437',paddingTop:22,fontSize:31,lineHeight:1.35,color:'#c3c4b8',minHeight:86}}>{scene.voice}</div>
  </AbsoluteFill>;
};

export const Closeness90:React.FC = () => {
  const f=useCurrentFrame(); const {fps,durationInFrames}=useVideoConfig();
  return <AbsoluteFill style={{backgroundColor:'#10120e',color:cream,fontFamily:font,backgroundImage:'radial-gradient(ellipse at 68% 38%, #30322666, transparent 65%)'}}>
    <style>{`@font-face{font-family:ClosenessTitle;src:url('${staticFile('fonts/DrukCyr-Bold.woff2')}')}@font-face{font-family:ClosenessBody;src:url('${staticFile('fonts/Evolventa-Bold.otf')}')}`}</style>
    <div style={{position:'absolute',inset:0,opacity:0.08,backgroundImage:'linear-gradient(#b5b7a0 1px,transparent 1px),linear-gradient(90deg,#b5b7a0 1px,transparent 1px)',backgroundSize:'90px 90px'}}/>
    <div style={{position:'absolute',left:110,top:57,fontSize:23,color:muted,letterSpacing:4}}>СОСЕДИ НА ОДНОЙ ПЛАНЕТЕ <span style={{marginLeft:30,color:gold}}>01</span></div>
    <div style={{position:'absolute',right:110,top:57,fontSize:21,color:muted}}>АНИМАТИК · БЕЗ ОЗВУЧКИ АВТОРА</div>
    {CLOSENESS_SCENES.map(s=><Sequence key={s.from} name={s.label} from={Math.round(s.from*fps)} durationInFrames={Math.round(s.to*fps)-Math.round(s.from*fps)}><SceneView scene={s}/></Sequence>)}
    <div style={{position:'absolute',bottom:0,left:0,height:5,width:`${f/durationInFrames*100}%`,background:gold}}/>
  </AbsoluteFill>;
};
