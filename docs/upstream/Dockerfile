FROM flakehunter-replay:local
USER root
RUN pip install --no-cache-dir pyserial==3.5 pycryptodome==3.23.0 simplejson==3.20.2 PyYAML==6.0.3 pyaml==25.7.0
COPY *.tar.gz /data/
COPY replay.sh /replay.sh
USER 65534:65534
ENTRYPOINT ["sh","/replay.sh"]
