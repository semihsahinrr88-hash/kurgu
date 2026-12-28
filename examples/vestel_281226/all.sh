cd ~/studio; export STUDIO_THEME=petrol SSL_CERT_FILE=/root/.ccr/ca-bundle.crt REQUESTS_CA_BUNDLE=/root/.ccr/ca-bundle.crt NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt
rm -rf v1/edit/clips_graded v1/edit/embed v1/edit/base.mp4 v1/edit/base_t.mp4
python3 render.py v1/edit/edl.json -o v1/edit/base.mp4 --no-subtitles --no-loudnorm >v1/base.log 2>&1
python3 teeth_video.py v1/edit/base.mp4 v1/edit/tmp_t.mp4 >/dev/null 2>&1; mv v1/edit/tmp_t.mp4 v1/edit/base_t.mp4
python3 embed_word.py v1/edit 2>&1 | tail -1
bash v1/fin.sh 2>&1 | tail -4
python3 qa_final.py v1/edit v1/edit/final.mp4 2>&1 | tail -8
python3 export.py teslim v1/edit/final.mp4 "v1/edit/Vestel Togg yeni kartlar.mp4" 2>&1 | tail -1
cd v1/edit; i=0; rm -f q_*.jpg; for t in 0.8 2.6 4.8 7.2 8.2 10 15 18.8 20.8 23.2 26 31 34.8 37 41 43.6 44.8 47 48.8 50.6; do i=$((i+1)); ffmpeg -v error -y -ss $t -i final.mp4 -frames:v 1 -vf scale=300:-1 $(printf q_%02d.jpg $i); done; ffmpeg -v error -y -i q_%02d.jpg -vf tile=10x2 -frames:v 1 qs.jpg; echo ALLDONE
