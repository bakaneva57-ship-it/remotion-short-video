#!/bin/zsh
# Синтетические проверки audio_channels. Всё создаётся только в tests/work/. Запуск: zsh tests/run_tests.sh
cd "$(dirname "$0")"; W=work; mkdir -p $W
PY=/Users/darabakaneva/content-factory/engine/remotion/.venv/bin/python
M=../patch/engine/factory/audio_channels.py
F() { ffmpeg -v error -y "$@"; }
A="sine=f=440:d=6:r=48000"; B="sine=f=660:d=6:r=48000"
# 1 левый активный / правый тихий
F -f lavfi -i "$A" -f lavfi -i "anullsrc=r=48000:cl=mono:d=6" -filter_complex "[0][1]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR" -c:a aac $W/1_left_only.m4a
# 2 наоборот
F -f lavfi -i "anullsrc=r=48000:cl=mono:d=6" -f lavfi -i "$A" -filter_complex "[0][1]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR" -c:a aac $W/2_right_only.m4a
# 3 корректное моно
F -f lavfi -i "$A" -ac 1 -c:a aac $W/3_mono.m4a
# 4 настоящее стерео, разные сигналы
F -f lavfi -i "$A" -f lavfi -i "$B" -filter_complex "[0][1]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR" -c:a aac $W/4_stereo.m4a
# 5 участки: 0-2 с только L, 2-4 с только R, 4-6 оба  (по очереди -> блок)
F -f lavfi -i "$A" -f lavfi -i "$B" -filter_complex "[0]volume='if(lt(t,2),1,0)':eval=frame[l];[1]volume='if(between(t,2,4),1,0)':eval=frame[r];[l][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR" -c:a aac $W/5_alternating.m4a
# 6 левый мёртв только на последних 2 с, до этого настоящее стерео (частичный -> блок)
F -f lavfi -i "$A" -f lavfi -i "$B" -filter_complex "[0]anull[l];[1]volume='if(lt(t,4),1,0)':eval=frame[r];[l][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR" -c:a aac $W/6_partial.m4a
# 7 стерео с пустой правой на 0,2 с (короткий провал, не дефект)
F -f lavfi -i "$A" -f lavfi -i "$B" -filter_complex "[1]volume='if(between(t,1,1.2),0,1)':eval=frame[r];[0][r]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR" -c:a aac $W/7_short_gap.m4a
# 8 dual-mono (одно и то же в оба канала)
F -f lavfi -i "$A" -filter_complex "[0]asplit[a][b];[a][b]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR" -c:a aac $W/8_dual_mono.m4a
# 9 видео с мёртвым правым каналом и тихие правый шум -70 дБ (как с петлички)
F -f lavfi -i "testsrc=d=6:s=160x90:r=30" -f lavfi -i "$A" -f lavfi -i "anoisesrc=d=6:a=0.0003:r=48000" -filter_complex "[1][2]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR[a]" -map 0:v -map "[a]" -c:v libx264 -c:a aac -shortest $W/9_video_leftdead.mp4
# 10 тишина
F -f lavfi -i "anullsrc=r=48000:cl=stereo:d=6" -c:a aac $W/10_silence.m4a
for f in $W/[0-9]*(.N); do echo "== $(basename $f)"; $PY $M check $f; echo "   код выхода: $?"; done
echo; echo "### ИСПРАВЛЕНИЕ"
for n in 1_left_only 2_right_only 9_video_leftdead; do f=$(ls $W/$n.*); $PY $M fix $f $W/fixed_$n.${f##*.}; echo "   код: $?"; $PY $M check $W/fixed_$n.${f##*.}; done
for n in 4_stereo 5_alternating 6_partial 3_mono; do f=$(ls $W/$n.*); $PY $M fix $f $W/fixed_$n.${f##*.}; echo "   код: $? ($n)"; done
echo; echo "### gate"
$PY -c "
import sys; sys.path.insert(0,'../patch/engine/factory')
import audio_channels as a
for n in ['4_stereo.m4a','1_left_only.m4a','5_alternating.m4a']:
    try: print(n, a.gate('work/'+n)['kind'])
    except SystemExit as e: print(n,'SystemExit:',e)
"
