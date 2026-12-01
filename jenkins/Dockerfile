# ---------- Jenkins controller with Docker CLI + Python ----------
FROM jenkins/jenkins:lts-jdk21

USER root

# Python is needed for the lint/test stages
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip curl \
 && rm -rf /var/lib/apt/lists/*

# Docker CLI (+ buildx plugin) copied from the official image.
# The Docker *engine* is your laptop's Docker Desktop, reached through the mounted socket.
COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=docker:cli /usr/local/libexec/docker/cli-plugins/docker-buildx /usr/local/libexec/docker/cli-plugins/docker-buildx

# Pre-install the plugins the pipeline needs
USER jenkins
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
