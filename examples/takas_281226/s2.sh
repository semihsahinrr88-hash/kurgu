cd ~/studio; export KESIT_DOLDUR=0.77; E=v6/edit; S=$E/s2; B=$E/base_t.mp4; rm -f $S/*.src.*
python3 tahta.py $S/tahta1.json --base $B --at 9.35 --dur 27.417 -o $S/tahta1.mp4 2>&1 | tail -1
python3 tahta.py $S/hook.json --base $B --at 0 --dur 9.35 -o $S/hook.mp4 2>&1 | tail -1
python3 tahta.py $S/son.json --base $B --at 36.767 --dur 5.383 -o $S/son.mp4 2>&1 | tail -1
python3 s2_birlestir.py goruntu $E --base $B --seg $S/hook.mp4@0 --seg $S/tahta1.mp4@9.35 --seg $S/son.mp4@36.767 -o $E/s2_stage1.mp4 2>&1 | tail -2
python3 s2_altyazi.py $E --face $E/s2_stage1.mp4 --tahta 9.35-36.767:950 --gizle 9.24-9.80 --gizle 36.36-36.77 --video-y 1550 -o $E/kcap.mov 2>&1 | tail -2
python3 s2_birlestir.py bitir $E --stage1 $E/s2_stage1.mp4 --kcap $E/kcap.mov -o $E/final.mp4 2>&1 | tail -4
echo S2DONE
