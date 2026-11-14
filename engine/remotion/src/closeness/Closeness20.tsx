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
  return <AbsoluteFill><OffthreadVideo src={staticFile('closeness20/medium-152798.mp4')} startFrom={Math.round(5*fps)} muted style={{width:'100%',height:'100%',objectFit:'cover',filter:'saturate(0.55) contrast(1.05) brightness(0.85)'}}/></AbsoluteFill>;
};

export const Closeness20:React.FC=()=>{
  const {fps}=useVideoConfig();
  return <AbsoluteFill style={{background:'#090a07'}}>
    <Sequence name="Два героя" from={0} durationInFrames={Math.round(4.5*fps)}><Pair intro/></Sequence>
    <Sequence name="Работа · общий" from={135} durationInFrames={23}><Career trim={0} scale={1}/></Sequence>
    <Sequence name="Работа · ближе" from={158} durationInFrames={18}><Career trim={1} scale={1.14}/></Sequence>
    <Sequence name="Работа · общий" from={176} durationInFrames={19}><Career trim={2} scale={1.04}/></Sequence>
    <Sequence name="Работа · лицо" from={195} durationInFrames={19}><Career trim={3} scale={1.22}/></Sequence>
    <Sequence name="Работа · средний" from={214} durationInFrames={11}><Career trim={4} scale={1.08}/></Sequence>
    <Sequence name="Работа · ближе" from={225} durationInFrames={19}><Career trim={4.6} scale={1.14}/></Sequence>
    <Sequence name="Работа · общий" from={244} durationInFrames={19}><Career trim={5.5} scale={1.05}/></Sequence>
    <Sequence name="Работа · руки" from={263} durationInFrames={22}><Career trim={6.5} scale={1.25} focus="70% 75%"/></Sequence>
    <Sequence name="Работа · средний" from={285} durationInFrames={15}><Career trim={7.5} scale={1.13}/></Sequence>
    <Sequence name="Работа · общий" from={300} durationInFrames={26}><Career trim={8.2} scale={1}/></Sequence>
    <Sequence name="Работа · ближе" from={326} durationInFrames={19}><Career trim={9.3} scale={1.17}/></Sequence>
    <Sequence name="Работа · выход" from={345} durationInFrames={15}><Career trim={10.2} scale={1.03}/></Sequence>
    <Sequence name="Второй герой · фото" from={12*fps} durationInFrames={64}><SecondPortrait/></Sequence>
    <Sequence name="Деталь · близость" from={424} durationInFrames={116}><Hands/></Sequence>
    <Sequence name="Возврат к выбору" from={18*fps} durationInFrames={2*fps}><Pair/></Sequence>
    <AbsoluteFill style={{pointerEvents:'none',background:'radial-gradient(ellipse at 50% 43%, transparent 27%, rgba(4,5,2,0.14) 56%, rgba(3,4,2,0.6) 85%, rgba(2,3,1,0.86) 110%)',boxShadow:'inset 0 0 48px 12px #0005'}}/>
    <Audio src={staticFile('closeness20/scratch-voice.wav')}/>
  </AbsoluteFill>;
};
