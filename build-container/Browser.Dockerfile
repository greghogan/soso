ARG COMPILER=soso-builder:development
FROM ${COMPILER}
RUN uv pip install --system --no-cache beautifulsoup4==4.14.3 playwright==1.58.0 mypy==1.19.1 ruff==0.14.10 && apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends chromium-headless-shell=156.0.8078.149-1~deb13u1 && rm -rf /var/lib/apt/lists/*
ENV SOSO_CHROMIUM=/usr/bin/chromium-headless-shell HOME=/tmp PYTHONPATH=/source PYTHONDONTWRITEBYTECODE=1
WORKDIR /source
ENTRYPOINT ["python"]
