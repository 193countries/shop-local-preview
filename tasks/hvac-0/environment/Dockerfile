FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
RUN useradd -m -s /bin/sh buyer && mkdir -m 700 -p /srv/market && mkdir /work && chown buyer:buyer /work
COPY server.py interaction.py /srv/market/
COPY market-95cedbbb54b6821bc5276688b8892630374e156ff080cd95d3f56613a570a1a8.json /srv/market/market.json
RUN echo "95cedbbb54b6821bc5276688b8892630374e156ff080cd95d3f56613a570a1a8  /srv/market/market.json" | sha256sum -c -
COPY market /usr/local/bin/market
RUN chmod 755 /usr/local/bin/market && chmod -R go-rwx /srv/market
WORKDIR /work
ENTRYPOINT ["python3", "-I", "-c", "import runpy,sys;sys.path.insert(0,'/srv/market');sys.argv=['server.py'];runpy.run_path('/srv/market/server.py',run_name='__main__')"]
