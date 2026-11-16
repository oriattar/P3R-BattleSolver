FROM python:3.10-slim-bookworm

ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=$USER_UID

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PATH=/home/${USERNAME}/.local/bin:${PATH}

# System tools useful for development
RUN apt-get update && apt-get install -y --no-install-recommends \
        git \
        curl \
        build-essential \
        sudo \
        openssh-client \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Non-root user with passwordless sudo (VS Code connects as this user)
RUN groupadd --gid ${USER_GID} ${USERNAME} \
    && useradd --uid ${USER_UID} --gid ${USER_GID} -m -s /bin/bash ${USERNAME} \
    && echo "${USERNAME} ALL=(root) NOPASSWD:ALL" > /etc/sudoers.d/${USERNAME} \
    && chmod 0440 /etc/sudoers.d/${USERNAME}

# Debugger + common dev tools
RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && pip install --no-cache-dir debugpy pytest ipykernel

USER ${USERNAME}
WORKDIR /workspace
