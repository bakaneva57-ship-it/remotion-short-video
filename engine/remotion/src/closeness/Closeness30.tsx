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

const Meeting:React.FC=()=> <AbsoluteFill><OffthreadVideo src={staticFile('closeness20/medium-50295.mp4')} startFrom={90} muted style={{width:'100%',height:'100%',objectFit:'cover',filter:tone}}/></AbsoluteFill>;
const Chat:React.FC=()=>{
 const f=useCurrentFrame(); const text='Расскажи. Я слушаю.';
 return <AbsoluteFill style={{overflow:'hidden',background:'#080b0b'}}>
 <OffthreadVideo src={staticFile('closeness20/medium-215751.mp4')} startFrom={240} muted style={{width:'100%',height:'100%',objectFit:'cover',filter:'saturate(0.3) brightness(0.35)',transform:'scale(1.45)',transformOrigin:'68% 40%'}}/>
 <div style={{position:'absolute',left:650,top:170,width:470,height:330,padding:28,boxSizing:'border-box',background:'#121a1be8',border:'1px solid #879b9655',borderRadius:12,boxShadow:'0 20px 80px #000a',transform:`perspective(1500px) rotateY(-8deg) scale(${interpolate(f,[0,273],[0.97,1.035],clamp)})`,opacity:interpolate(f,[0,15],[0,1],clamp)}}>
 <div style={{display:'flex',gap:6,borderBottom:'1px solid #ffffff18',paddingBottom:18}}>{[0,1,2].map(x=><span key={x} style={{width:6,height:6,borderRadius:6,background:'#9bb4a7'}}/>)}</div>
 <div style={{marginTop:68,fontFamily:'Arial, sans-serif',fontSize:27,lineHeight:1.5,color:'#e4e9df'}}>{text.slice(0,Math.max(0,Math.floor((f-65)/3)))}<span style={{opacity:Math.floor(f/14)%2}}>▏</span></div></div>
 </AbsoluteFill>;
};
export const Closeness30:React.FC=()=> <AbsoluteFill style={{background:'#090a07'}}>
 <Sequence name="Вопрос · два героя" from={0} durationInFrames={90}><Pair intro/></Sequence>
 <Sequence name="Первый · работа" from={90} durationInFrames={270}><Career trim={0.5} scale={1}/></Sequence>
 <Sequence name="Второй · портрет" from={360} durationInFrames={54}><SecondPortrait/></Sequence>
 <Sequence name="Второй · встреча" from={414} durationInFrames={72}><Meeting/></Sequence>
 <Sequence name="Деталь · близость" from={486} durationInFrames={74}><Hands/></Sequence>
 <Sequence name="Возврат к выбору" from={560} durationInFrames={67}><Pair/></Sequence>
 <Sequence name="Третий собеседник · переписка" from={627} durationInFrames={273}><Chat/></Sequence>
 <AbsoluteFill style={{pointerEvents:'none',background:'radial-gradient(ellipse at 50% 43%, transparent 27%, rgba(4,5,2,0.14) 56%, rgba(3,4,2,0.6) 85%, rgba(2,3,1,0.86) 110%)',boxShadow:'inset 0 0 48px 12px #0005'}}/>
 <Audio src={staticFile('closeness30/scratch-voice.wav')}/>
</AbsoluteFill>;
