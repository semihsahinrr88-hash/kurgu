set -e; v=$1; E=~/studio/$v/edit; cd ~/studio; export STUDIO_THEME=petrol
SKIP=$(grep -h "^skip:" /tmp/fin_${v}_skip.txt 2>/dev/null | cut -d' ' -f2)
python3 kcap.py $E -o $E/kcap.mov ${SKIP:+--skip $SKIP} --y-max 1420 2>&1 | grep -E "uyarı|yüz takibi"
python3 compose_gen.py $E > /tmp/compose_$v.log 2>&1; echo compose ok
python3 ~/kurgu/examples/geri_alim/rebuild_audio.py $E $E/stage2.mp4 $E/stage2a.mp4 >/dev/null
bash /tmp/remix.sh $v
