cd ~/studio; export STUDIO_THEME=petrol SSL_CERT_FILE=/root/.ccr/ca-bundle.crt REQUESTS_CA_BUNDLE=/root/.ccr/ca-bundle.crt NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt
python3 render.py v2/edit/edl.json -o v2/edit/base.mp4 --no-subtitles --no-loudnorm >v2/base.log 2>&1
python3 teeth_video.py v2/edit/base.mp4 v2/edit/tmp_t.mp4 >/dev/null 2>&1; mv v2/edit/tmp_t.mp4 v2/edit/base_t.mp4
python3 embed_word.py v2/edit 2>&1 | tail -1; echo ONDONE
