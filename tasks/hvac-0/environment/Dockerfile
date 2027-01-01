FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
RUN useradd -m -s /bin/sh buyer && mkdir -m 700 -p /srv/market && mkdir /work && chown buyer:buyer /work
COPY server.py interaction.py /srv/market/
COPY market-8d7ebcba053d67cb235a63e8a811f0d45cff8990fb13c00f6ac3d3aa8dd57fad.json /srv/market/market.json
RUN echo "8d7ebcba053d67cb235a63e8a811f0d45cff8990fb13c00f6ac3d3aa8dd57fad  /srv/market/market.json" | sha256sum -c -
COPY market /usr/local/bin/market
RUN chmod 755 /usr/local/bin/market && chmod -R go-rwx /srv/market
WORKDIR /work
# PID 1 runs server.py as root to own /srv/market (chmod 700); Harbor executes agents as unprivileged user 'buyer' per task.toml.
ENTRYPOINT ["python3", "-I", "-c", "import runpy,sys;sys.path.insert(0,'/srv/market');sys.argv=['server.py'];runpy.run_path('/srv/market/server.py',run_name='__main__')"]
