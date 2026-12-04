ARG BASE=python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
FROM ${BASE}
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends prusa-slicer=2.9.2+dfsg-1 libgl1 libglu1-mesa && rm -rf /var/lib/apt/lists/*
RUN python -m pip install --no-cache-dir cadquery==2.6.1 cadquery-ocp==7.8.1.1.post1 trimesh==5.2.4 scipy==1.16.3 pillow==13.0.0
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1
WORKDIR /lab
ENTRYPOINT ["python", "/lab/rebuild.py"]
