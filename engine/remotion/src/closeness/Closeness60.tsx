// Монтажная проба по первым 20 с оригинала: портреты → видео героя → фото → деталь → портреты.
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const tone='saturate(0.6) contrast(1.04) brightness(0.92)';
const clamp={extrapolateLeft:'clamp' as const,extrapolateRight:'clamp' as const};

const Pair:React.FC<{intro?:boolean}>=({intro=false})=>{
  const f=useCurrentFrame();
  return <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 38%, #18190e 0%, #0a0b07 58%, #070805 100%)'}}>
    {[{x:238,file:'portrait-a.jpg',delay:0},{x:664,file:'portrait-b.jpg',delay:5}].map(({x,file,delay})=><div key={file} style={{position:'absolute',left:x,top:98,width:377,height:405,border:'1px solid #77776d',boxShadow:'0 0 20px #a8aca22b',overflow:'hidden',opacity:intro?interpolate(f,[delay,delay+6],[0,1],clamp):1,filter:intro?`blur(${interpolate(f,[delay,delay+8],[7,0],clamp)}px)`:'none'}}>
      <Img src={staticFile(`closeness20/${file}`)} style={{width:'100%',height:'100%',objectFit:'cover',filter:tone}}/>
    </div>)}
    {intro&&<div style={{position:'absolute',top:533,width:'100%',textAlign:'center',fontFamily:'Arial, sans-serif',fontSize:12,letterSpacing:2,color:'#aaa99b',opacity:interpolate(f,[15,23,95,115],[0,0.8,0.8,0],clamp)}}>УСЛОВНЫЕ ОБРАЗЫ</div>}
  </AbsoluteFill>;
};

const Career:React.FC<{trim:number;scale:number;focus?:string}>=({trim,scale,focus='44% 45%'})=>{
  const f=useCurrentFrame();const {fps}=useVideoConfig();
  return <AbsoluteFill style={{overflow:'hidden',background:'#12130e'}}>
    <OffthreadVideo src={staticFile('closeness20/medium-215751.mp4')} startFrom={Math.round(trim*fps)} muted
      style={{width:'100%',height:'100%',objectFit:'cover',filter:tone,transformOrigin:focus,transform:`scale(${scale+interpolate(f,[0,24],[0,0.016],clamp)})`}}/>
  </AbsoluteFill>;
};

const SecondPortrait:React.FC=()=>{
  const f=useCurrentFrame();
  return <AbsoluteFill style={{overflow:'hidden',background:'#12130e'}}><Img src={staticFile('closeness20/hero-b.jpg')} style={{width:'100%',height:'100%',objectFit:'cover',filter:tone,transform:`scale(${interpolate(f,[0,64],[1.01,1.075],clamp)})`}}/></AbsoluteFill>;
};

const Hands:React.FC=()=>{
  const {fps}=useVideoConfig();
  return <AbsoluteFill style={{overflow:'hidden'}}><OffthreadVideo src={staticFile('closeness20/medium-152798.mp4')} startFrom={Math.round(5*fps)} muted style={{width:'100%',height:'100%',objectFit:'cover',filter:'saturate(0.55) contrast(1.05) brightness(0.85)'}}/></AbsoluteFill>;
};


const Clip:React.FC<{file:string;trim?:number;focus?:string}>=({file,trim=0,focus='50% 50%'})=>{
 const {fps}=useVideoConfig();
 return <AbsoluteFill style={{overflow:'hidden'}}><OffthreadVideo src={staticFile(`closeness20/${file}`)} startFrom={Math.round(trim*fps)} muted style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:focus,filter:tone}}/></AbsoluteFill>;
};
const Chat:React.FC<{quote?:boolean}>=({quote=false})=>{
 const f=useCurrentFrame();const text=quote?'Я не готов. Не жди меня.':'Расскажи. Я слушаю.';
 return <AbsoluteFill style={{background:'#111614',overflow:'hidden'}}>
  <OffthreadVideo src={staticFile('closeness20/px-42305.mp4')} startFrom={45} muted style={{width:'100%',height:'100%',objectFit:'cover',filter:'saturate(0.4) brightness(0.5)'}}/>
  <div style={{position:'absolute',left:660,top:160,width:470,height:340,background:'#101b1bed',border:'1px solid #75857977',borderRadius:10,padding:34,boxSizing:'border-box',boxShadow:'0 20px 70px #0009',transform:`perspective(1600px) rotateY(-7deg) scale(${interpolate(f,[0,190],[0.97,1.03],clamp)})`,opacity:interpolate(f,[0,8],[0,1],clamp)}}>
   <div style={{color:'#92a29a',fontSize:11,letterSpacing:2,fontFamily:'Arial',borderBottom:'1px solid #ffffff18',paddingBottom:20}}>УСЛОВНАЯ ПЕРЕПИСКА</div>
   <div style={{color:'#f2f1e8',fontSize:29,fontFamily:'Arial',lineHeight:1.5,marginTop:56}}>{text.slice(0,Math.max(0,Math.floor((f-10)/2)))}<span style={{opacity:Math.floor(f/14)%2}}>▏</span></div>
  </div>
 </AbsoluteFill>;
};
const FirstPortrait:React.FC<{detail?:boolean}>=({detail=false})=>{
 const f=useCurrentFrame();
 return <AbsoluteFill style={{overflow:'hidden',background:'#10110c'}}>
  <Img src={staticFile('closeness20/portrait-a.jpg')} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:'50% 38%',filter:tone,transform:`scale(${interpolate(f,[0,150],[1,1.035],clamp)})`}}/>
  {detail&&<div style={{position:'absolute',left:70,bottom:70,fontFamily:'Arial',fontSize:35,fontWeight:700,color:'#e7cf78',textShadow:'0 2px 20px #000'}}>Серьёзных отношений не обещал</div>}
 </AbsoluteFill>;
};
export const Closeness60:React.FC=()=> <AbsoluteFill style={{background:'#090a07'}}>
 <Sequence name="Вопрос · два героя" from={0} durationInFrames={134}><Pair intro/></Sequence>
 <Sequence name="Первый · сначала заработаю" from={134} durationInFrames={144}><Career trim={0.5} scale={1}/></Sequence>
 <Sequence name="Успех · деловая встреча" from={278} durationInFrames={81}><Clip file="px-268230.mp4" trim={1}/></Sequence>
 <Sequence name="Деньги и работа · деталь" from={359} durationInFrames={86}><Clip file="px-3576.mp4" trim={1}/></Sequence>
 <Sequence name="Второй · знакомство" from={445} durationInFrames={72}><SecondPortrait/></Sequence>
 <Sequence name="Хочу быть сейчас · встреча" from={517} durationInFrames={66}><Clip file="medium-50295.mp4" trim={3}/></Sequence>
 <Sequence name="Не из-за денег · руки" from={583} durationInFrames={58}><Hands/></Sequence>
 <Sequence name="Выбор · запомни ответ" from={641} durationInFrames={102}><Pair/></Sequence>
 <Sequence name="Ещё один собеседник · человек перед экраном" from={743} durationInFrames={113}><Clip file="px-42305.mp4" trim={1}/></Sequence>
 <Sequence name="Всегда найдутся слова · ответ" from={856} durationInFrames={126}><Chat/></Sequence>
 <Sequence name="Менее одинокой · контакт с экраном" from={982} durationInFrames={93}><Clip file="px-180.mp4" trim={0.2}/></Sequence>
 <Sequence name="Это нейросеть · переписка" from={1075} durationInFrames={107}><Chat/></Sequence>
 <Sequence name="Между нами · два человека" from={1182} durationInFrames={123}><Pair/></Sequence>
 <Sequence name="А теперь деталь · первый герой" from={1305} durationInFrames={65}><FirstPortrait/></Sequence>
 <Sequence name="Не готов · честный ответ" from={1370} durationInFrames={114}><Chat quote/></Sequence>
 <Sequence name="Максимум интрижка · встреча" from={1484} durationInFrames={87}><Clip file="medium-50295.mp4" trim={6}/></Sequence>
 <Sequence name="Может быть больно · портрет" from={1571} durationInFrames={112}><FirstPortrait/></Sequence>
 <Sequence name="Не обещал отношений · разворот выбора" from={1683} durationInFrames={117}><FirstPortrait detail/></Sequence>
 <AbsoluteFill style={{pointerEvents:'none',background:'radial-gradient(ellipse at 50% 43%, transparent 27%, rgba(4,5,2,0.14) 56%, rgba(3,4,2,0.6) 85%, rgba(2,3,1,0.86) 110%)',boxShadow:'inset 0 0 48px 12px #0005'}}/>
 <Audio src={staticFile('closeness60/author-voice.wav')}/>
</AbsoluteFill>;
