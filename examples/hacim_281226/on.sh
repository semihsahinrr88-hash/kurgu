cd ~/studio; export STUDIO_THEME=petrol SSL_CERT_FILE=/root/.ccr/ca-bundle.crt REQUESTS_CA_BUNDLE=/root/.ccr/ca-bundle.crt
python3 render.py v4/edit/edl.json -o v4/edit/base.mp4 --no-subtitles --no-loudnorm >v4/base.log 2>&1
python3 teeth_video.py v4/edit/base.mp4 v4/edit/tmp_t.mp4 >/dev/null 2>&1; mv v4/edit/tmp_t.mp4 v4/edit/base_t.mp4; echo ONDONE
