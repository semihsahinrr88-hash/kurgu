cd ~/studio; export KESIT_DOLDUR=0.77; S=v4/edit/s2; rm -f $S/*.src.*
python3 tahta.py $S/tahta1.json --base v4/edit/base_t.mp4 --at 9.167 --dur 27.567 -o $S/tahta1.mp4 2>&1 | tail -1
python3 tahta.py $S/hook.json --base v4/edit/base_t.mp4 --at 0 --dur 9.167 -o $S/hook.mp4 2>&1 | tail -1
python3 tahta.py $S/son.json --base v4/edit/base_t.mp4 --at 36.733 --dur 8.3 -o $S/son.mp4 2>&1 | tail -1
python3 s2_birlestir.py goruntu v4/edit --base v4/edit/base_t.mp4 --seg $S/hook.mp4@0 --seg $S/tahta1.mp4@9.167 --seg $S/son.mp4@36.733 -o v4/edit/s2_stage1.mp4 2>&1 | tail -2
python3 s2_altyazi.py v4/edit --face v4/edit/s2_stage1.mp4 --tahta 9.167-36.733:936 --gizle 9.06-9.62 --gizle 36.33-36.74 --video-y 1490 -o v4/edit/kcap.mov 2>&1 | tail -2
echo S2DONE
