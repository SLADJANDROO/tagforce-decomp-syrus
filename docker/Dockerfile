# One environment for every contributor, on any OS: Linux x86_64 tools (matching build, wasm build, host build) and the
# emsdk. It holds no game data: your disc stays on your machine and is mounted with the repository.
FROM ubuntu:24.04
ARG EMSDK_VERSION=7.0.5
ENV DEBIAN_FRONTEND=noninteractive
RUN dpkg --add-architecture i386 && apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git make xz-utils unzip file \
      build-essential gcc-multilib \
      python3 python3-venv python3-pip \
      ffmpeg fonts-liberation \
      libx11-dev:i386 libgl-dev:i386 libfreetype-dev:i386 libasound2-dev:i386 libpng-dev:i386 \
      nodejs npm gh \
    && rm -rf /var/lib/apt/lists/*
# Claude Code and git settings: the agent runs inside the container, next to the tools it needs
RUN npm install -g @anthropic-ai/claude-code \
    && git config --system --add safe.directory '*'
# the emscripten SDK, pinned to the version the wasm build is tested with
RUN git clone --depth 1 https://github.com/emscripten-core/emsdk.git /opt/emsdk \
    && /opt/emsdk/emsdk install ${EMSDK_VERSION} && /opt/emsdk/emsdk activate ${EMSDK_VERSION} \
    && chmod -R a+rX /opt/emsdk
ENV EMSDK=/opt/emsdk \
    EMSDK_QUIET=1 \
    PSPDEV=/work/tools/ext/pspdev \
    HOME=/tmp/home \
    TAGFORCE_BIND=0.0.0.0
# every shell sees emcc and the pspdev tools once tools/setup_toolchain.sh has run
RUN printf '%s\n' '. /opt/emsdk/emsdk_env.sh >/dev/null 2>&1' 'export PATH="$PSPDEV/bin:$PATH"' > /etc/profile.d/tagforce.sh \
    && printf '%s\n' '[ -f /etc/profile.d/tagforce.sh ] && . /etc/profile.d/tagforce.sh' >> /etc/bash.bashrc
# python tools: pycdlib reads the disc image; playwright + Chromium let an agent look at the running game (tools/wasm_drive.py)
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/pw
RUN pip3 install --break-system-packages pycdlib playwright \
    && playwright install --with-deps chromium \
    && chmod -R a+rX /opt/pw && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /tmp/home && chmod 777 /tmp/home
WORKDIR /work
CMD ["bash", "-l"]
