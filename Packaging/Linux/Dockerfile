FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake pkg-config python3 python3-jinja2 python3-jsonschema git ca-certificates rsync libsdl2-dev libsdl2-image-dev libsdl2-ttf-dev libsdl2-mixer-dev libsdl2-net-dev libgtk-3-dev libassimp-dev libsodium-dev libavformat-dev libavcodec-dev libavutil-dev libswscale-dev libswresample-dev libgl1-mesa-dev xvfb xauth ffmpeg dpkg-dev libarchive-tools && rm -rf /var/lib/apt/lists/*
