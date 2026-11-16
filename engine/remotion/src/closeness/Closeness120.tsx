// Проба v5: контрастные вымышленные герои, эмоциональные ставки и Claude.
import React from 'react';
import {AbsoluteFill,Audio,Img,OffthreadVideo,Sequence,interpolate,staticFile,useCurrentFrame} from 'remotion';
const clamp={extrapolateLeft:'clamp' as const,extrapolateRight:'clamp' as const};
const serif='Georgia, serif';
const Photo:React.FC<{who:0|1;label?:string}>=({who,label})=>{
 const f=useCurrentFrame();
 return <AbsoluteFill style={{overflow:'hidden',background:'#111'}}>
  <Img src={staticFile('closeness120/cast-v5.png')} style={{position:'absolute',left:who===0?0:'-100%',width:'200%',height:'100%',objectFit:'cover',objectPosition:'50% 34%',transformOrigin:who===0?'25% 40%':'75% 40%',transform:`scale(${interpolate(f,[0,180],[1,1.025],clamp)})`}}/>
  {label&&<Accent text={label}/>}
 </AbsoluteFill>;
};
const Emotion:React.FC<{cell:0|1|2|3;label?:string}>=({cell,label})=>{
 const f=useCurrentFrame();return <AbsoluteFill style={{overflow:'hidden',background:'#111'}}>
  <div style={{position:'absolute',inset:0,transform:`scale(${interpolate(f,[0,180],[1.005,1.045],clamp)})`,transformOrigin:cell===1?'55% 55%':'50% 40%'}}>
   <Img src={staticFile('closeness120/emotions-v5.png')} style={{position:'absolute',width:'200%',height:'200%',left:cell%2?'-100%':0,top:cell>=2?'-100%':0}}/>
  </div>{label&&<Accent text={label}/>}
 </AbsoluteFill>;
};
const Accent:React.FC<{text:string}>=({text})=>{
 const f=useCurrentFrame();return <div style={{position:'absolute',bottom:65,left:65,right:65,color:'#fff3d7',fontFamily:serif,fontSize:45,fontWeight:700,lineHeight:1.15,textShadow:'0 3px 20px #000',opacity:interpolate(f,[0,7],[0,1],clamp)}}>{text}</div>;
};
const Pair:React.FC<{intro?:boolean;third?:boolean;labels?:boolean}>=({intro=false,third=false,labels=false})=>{
 const f=useCurrentFrame();const w=third?340:480;const h=third?450:535;
 return <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 45%,#28241e,#080a09 75%)',overflow:'hidden'}}>
  {[0,1].map((who)=><div key={who} style={{position:'absolute',left:(third?65:130)+who*(w+60),top:third?120:65,width:w,height:h,overflow:'hidden',border:'1px solid #d5c8ad66',boxShadow:'0 12px 65px #0008',opacity:intro?interpolate(f,[who*4,who*4+6],[0,1],clamp):1,filter:intro?`blur(${interpolate(f,[who*4,who*4+7],[6,0],clamp)}px)`:'none'}}>
   <Img src={staticFile('closeness120/cast-v5.png')} style={{position:'absolute',left:who===0?0:'-100%',width:'200%',height:'100%',objectFit:'cover'}}/>
   {labels&&<div style={{position:'absolute',bottom:0,width:'100%',padding:'20px 0',background:'linear-gradient(transparent,#000d)',color:'#f5eddf',textAlign:'center',fontFamily:serif,fontSize:26}}>{who===0?'Деньги есть. Отношений нет.':'Хочет быть рядом. Денег мало.'}</div>}
  </div>)}
  {intro&&<div style={{position:'absolute',top:627,width:'100%',textAlign:'center',color:'#b8ac99',fontFamily:'Arial',fontSize:12,letterSpacing:2}}>ВЫМЫШЛЕННЫЕ ГЕРОИ</div>}
  {third&&<div style={{position:'absolute',left:865,top:120,width:340,height:450,background:'#f4f1e9',border:'1px solid #d5c8ad66',display:'flex',alignItems:'center',justifyContent:'center',opacity:interpolate(f,[0,15],[0,1],clamp)}}><div style={{fontFamily:serif,fontSize:55,color:'#242320',textAlign:'center'}}><div style={{color:'#cb7658',fontSize:75}}>✳</div>Claude</div></div>}
 </AbsoluteFill>;
};
const Clip:React.FC<{file:string;trim?:number;label?:string;old?:boolean}>=({file,trim=0,label,old=false})=> <AbsoluteFill style={{background:'#0a0b08',overflow:'hidden'}}>
 <OffthreadVideo src={staticFile(`${old?'closeness20':'closeness120'}/${file}`)} startFrom={Math.round(trim*30)} muted style={{width:'100%',height:'100%',objectFit:'cover',filter:'saturate(0.78) contrast(1.035) brightness(0.98)'}}/>
 {label&&<Accent text={label}/>}
</AbsoluteFill>;
const Claude:React.FC<{promptOnly?:boolean}>=({promptOnly=false})=>{
 const f=useCurrentFrame();const answer='Расскажи, что случилось.';
 return <AbsoluteFill style={{background:'#eeece5',color:'#282822',padding:'45px 95px',fontFamily:'Arial',overflow:'hidden'}}>
  <div style={{display:'flex',alignItems:'center',gap:13,fontFamily:serif,fontSize:36,borderBottom:'1px solid #d7d4cb',paddingBottom:22}}><span style={{color:'#c97556',fontSize:44}}>✳</span>Claude <span style={{marginLeft:'auto',fontSize:12,fontFamily:'Arial',color:'#746d60'}}>ИЛЛЮСТРАЦИЯ ДИАЛОГА</span></div>
  <div style={{margin:'72px 0 0 270px',background:'#dfdcd3',borderRadius:15,padding:'24px 30px',fontSize:30,lineHeight:1.45}}>Мне одиноко. Можешь меня выслушать?</div>
  {!promptOnly&&<div style={{margin:'47px 40px 0 80px',fontFamily:serif,fontSize:36,lineHeight:1.4,opacity:interpolate(f,[5,12],[0,1],clamp)}}><span style={{color:'#c97556',marginRight:20}}>✳</span>{answer.slice(0,Math.max(0,Math.floor((f-10)/2)))}<span style={{opacity:Math.floor(f/13)%2}}>▏</span></div>}
  <div style={{position:'absolute',bottom:38,left:170,right:170,height:80,border:'1px solid #bfbab0',borderRadius:18,background:'#faf9f4',padding:'25px',boxSizing:'border-box',color:'#8e887b',fontSize:22}}>Ответить Claude… <span style={{float:'right',color:'#c97556'}}>↑</span></div>
 </AbsoluteFill>;
};
const Feed:React.FC=()=>{
 const f=useCurrentFrame();return <AbsoluteFill style={{background:'#10110f',overflow:'hidden'}}><div style={{position:'absolute',inset:0,filter:'blur(5px)',opacity:0.35}}><Clip file="stock-3152.mp4" trim={1}/></div>
  <div style={{position:'absolute',left:430,top:35,width:420,height:650,border:'9px solid #292a28',borderRadius:40,background:'#faf7f0',overflow:'hidden',transform:`translateY(${interpolate(f,[0,100],[10,-12],clamp)}px) rotate(-3deg)`}}>
   <div style={{fontSize:18,fontFamily:'Arial',padding:20,color:'#333'}}>ЧУЖАЯ КРАСИВАЯ ЖИЗНЬ</div><OffthreadVideo src={staticFile('closeness120/stock-85791.mp4')} muted startFrom={20} style={{width:'100%',height:440,objectFit:'cover'}}/>
   <div style={{padding:22,fontFamily:serif,fontSize:27,color:'#26241f'}}>А у других — сто роз.</div>
  </div>
 </AbsoluteFill>;
};
const Later:React.FC=()=>{
 const f=useCurrentFrame();const lines=['Деньги.','Квартира. Карьера.','Забыть прошлое.','Нагуляться.','Разобраться в себе.'];
 return <AbsoluteFill style={{background:'#121413',overflow:'hidden'}}><div style={{opacity:0.24}}><Clip file="px-3576.mp4" old trim={0}/></div>
  <div style={{position:'absolute',left:100,top:110,fontFamily:serif,color:'#f0e8dc',fontSize:41,lineHeight:1.62}}>{lines.map((x,i)=><div key={x} style={{opacity:interpolate(f,[i*26,i*26+7],[0,1],clamp),transform:`translateY(${interpolate(f,[i*26,i*26+7],[10,0],clamp)}px)`}}>{x}</div>)}</div>
 </AbsoluteFill>;
};
export const Closeness120:React.FC=()=> <AbsoluteFill style={{background:'#090a08'}}>
 <Sequence name="Хук · контраст двух мужчин" from={0} durationInFrames={134}><Pair intro/></Sequence>
 <Sequence name="Богатый и недоступный" from={134} durationInFrames={53}><Emotion cell={0}/></Sequence>
 <Sequence name="Не жди меня" from={187} durationInFrames={52}><Photo who={0} label="Не жди меня."/></Sequence>
 <Sequence name="Соблазн · дорогой вечер" from={239} durationInFrames={63}><Clip file="stock-3152.mp4" trim={1}/></Sequence>
 <Sequence name="Максимум интрижка · роскошь" from={302} durationInFrames={67}><Clip file="stock-28543.mp4" trim={2}/></Sequence>
 <Sequence name="Второй · обычный тёплый парень" from={369} durationInFrames={64}><Photo who={1}/></Sequence>
 <Sequence name="Я хочу быть сейчас" from={433} durationInFrames={65}><Clip file="medium-152798.mp4" old trim={5}/></Sequence>
 <Sequence name="Не из-за денег · небольшой букет" from={498} durationInFrames={73}><Emotion cell={1}/></Sequence>
 <Sequence name="Кого выбрала · повторить выбор" from={571} durationInFrames={93}><Pair labels/></Sequence>
 <Sequence name="Третий собеседник · интрига" from={664} durationInFrames={85}><Emotion cell={3}/></Sequence>
 <Sequence name="Всегда есть слова · Claude" from={749} durationInFrames={92}><Claude promptOnly/></Sequence>
 <Sequence name="Отклик Claude" from={841} durationInFrames={83}><Claude/></Sequence>
 <Sequence name="Менее одинокой" from={924} durationInFrames={87}><Emotion cell={3}/></Sequence>
 <Sequence name="Узнаваемый Claude · раскрытие" from={1011} durationInFrames={88}><Claude/></Sequence>
 <Sequence name="Что останется между людьми" from={1099} durationInFrames={117}><Pair third/></Sequence>
 <Sequence name="Второй действительно хочет" from={1216} durationInFrames={70}><Photo who={1}/></Sequence>
 <Sequence name="Вместе расти · контакт" from={1286} durationInFrames={70}><Clip file="medium-152798.mp4" old trim={12}/></Sequence>
 <Sequence name="Пять роз" from={1356} durationInFrames={74}><Emotion cell={1} label="Пять роз."/></Sequence>
 <Sequence name="Вместо ста" from={1430} durationInFrames={55}><Clip file="stock-132104.mp4" trim={1} label="Вместо ста."/></Sequence>
 <Sequence name="Личный сюрприз · деталь" from={1485} durationInFrames={69}><Clip file="stock-189020.mp4" trim={1}/></Sequence>
 <Sequence name="Сравнение с чужими подарками" from={1554} durationInFrames={104}><Feed/></Sequence>
 <Sequence name="Но не сегодня" from={1658} durationInFrames={63}><Emotion cell={1}/></Sequence>
 <Sequence name="На самое необходимое" from={1721} durationInFrames={69}><Clip file="stock-50622.mp4" trim={1}/></Sequence>
 <Sequence name="Даже на еду · обычный быт" from={1790} durationInFrames={84}><Clip file="stock-267.mp4" trim={0.5}/></Sequence>
 <Sequence name="Ему страшно · счета" from={1874} durationInFrames={83}><Emotion cell={2}/></Sequence>
 <Sequence name="Не может позаботиться" from={1957} durationInFrames={69}><Emotion cell={2} label="Хочу. Но не справляюсь."/></Sequence>
 <Sequence name="Тебе тоже страшно" from={2026} durationInFrames={108}><Emotion cell={3}/></Sequence>
 <Sequence name="На тебе слишком многое" from={2134} durationInFrames={71}><Clip file="px-180.mp4" old trim={0.3}/></Sequence>
 <Sequence name="Нет очевидного победителя" from={2205} durationInFrames={91}><Pair/></Sequence>
 <Sequence name="Доход не отвечает" from={2296} durationInFrames={67}><Clip file="stock-50622.mp4" trim={4}/></Sequence>
 <Sequence name="Хотеть близости" from={2363} durationInFrames={88}><Clip file="medium-152798.mp4" old trim={17}/></Sequence>
 <Sequence name="Отвечать за слова" from={2451} durationInFrames={77}><Photo who={0} label="А ты на него надеешься."/></Sequence>
 <Sequence name="Другая надежда" from={2528} durationInFrames={62}><Emotion cell={2}/></Sequence>
 <Sequence name="Ждать идеального · знакомый цикл" from={2590} durationInFrames={85}><Clip file="px-3576.mp4" old trim={1}/></Sequence>
 <Sequence name="Когда начинать · возврат" from={2675} durationInFrames={73}><Pair/></Sequence>
 <Sequence name="Раунд первый · готовность" from={2748} durationInFrames={72}><Emotion cell={2} label="Когда я наконец буду готов?"/></Sequence>
 <Sequence name="Деньги · список условий" from={2820} durationInFrames={196}><Later/></Sequence>
 <Sequence name="Понять куда иду" from={3016} durationInFrames={85}><Clip file="px-42305.mp4" old trim={1}/></Sequence>
 <Sequence name="Ещё немного · мечта" from={3101} durationInFrames={76}><Emotion cell={1}/></Sequence>
 <Sequence name="Нет ресурса · настоящее" from={3177} durationInFrames={76}><Emotion cell={2}/></Sequence>
 <Sequence name="Иногда честно" from={3253} durationInFrames={70}><Photo who={0}/></Sequence>
 <Sequence name="Иногда удобное потом" from={3323} durationInFrames={69}><Emotion cell={3}/></Sequence>
 <Sequence name="Хочу получать тепло сейчас" from={3392} durationInFrames={70}><Claude/></Sequence>
 <Sequence name="Как различить · следующий вопрос" from={3462} durationInFrames={78}><Pair labels/></Sequence>
 <AbsoluteFill style={{pointerEvents:'none',background:'radial-gradient(ellipse at 50% 45%,transparent 35%,#02030217 65%,#02030277 100%)'}}/>
 <Audio src={staticFile('closeness120/author-voice-v5.wav')}/>
</AbsoluteFill>;
