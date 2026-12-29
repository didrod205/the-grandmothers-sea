# 소리 재기: raw s16le 48k 스테레오 -> LUFS, 최고값, 구간별
export PATH=/opt/homebrew/bin:$PATH; f=$1; I="-nostdin -hide_banner -f s16le -ar 48000 -ac 2 -i $f"
m(){ ffmpeg $I -af atrim=start=$1:duration=$2,asetpts=N/SR/TB,ebur128=peak=true -f null - 2>&1 | awk '/Summary/{s=1} s&&/ I:/{i=$2} s&&/Peak:/{p=$2} END{printf "%s LUFS, peak %s dB\n",i,p}'; }
echo "all $(m 0 999)"; [ -z "$2" ] && { echo "surface $(m 0 8)"; echo "under early $(m 9 12)"; echo "under late $(m 36 12)"; echo "emerge $(m 48 4)"; echo "end pad $(m 60 8)"; }
