cd ~/studio; export STUDIO_THEME=petrol SSL_CERT_FILE=/root/.ccr/ca-bundle.crt REQUESTS_CA_BUNDLE=/root/.ccr/ca-bundle.crt NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt
python3 render.py v3/edit/edl.json -o v3/edit/base.mp4 --no-subtitles --no-loudnorm >v3/base.log 2>&1
python3 teeth_video.py v3/edit/base.mp4 v3/edit/tmp_t.mp4 >/dev/null 2>&1; mv v3/edit/tmp_t.mp4 v3/edit/base_t.mp4
python3 embed_word.py v3/edit 2>&1 | tail -1; echo ONDONE
