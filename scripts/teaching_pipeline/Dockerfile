FROM eclipse-temurin:21-jdk AS java
FROM node:24-bookworm
ARG OPENCODE_VERSION=2.4.2
ARG CODEX_VERSION=0.172.0
COPY --from=java /opt/java/openjdk /opt/java/openjdk
ENV JAVA_HOME=/opt/java/openjdk
ENV PATH="${JAVA_HOME}/bin:${PATH}"
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    maven curl ca-certificates python3 bubblewrap \
 && npm install --global --allow-scripts=@opencode/cli "@opencode/cli@${OPENCODE_VERSION}" "@openai/codex@${CODEX_VERSION}" \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 10001 runner
RUN mkdir -p /workspace /home/runner/.m2 && chown -R 10001:10001 /workspace /home/runner/.m2
COPY proxy.py /opt/runner/proxy.py
USER 10001:10001
WORKDIR /workspace
ENTRYPOINT ["opencode"]
