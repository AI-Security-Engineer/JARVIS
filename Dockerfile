# JARVIS Framework — Multi-stage Container Build
# OS-agnostic: runs identically on Linux, macOS (Docker Desktop), Windows (WSL2/Docker)
# LLM-agnostic: works with Claude API, vLLM, LMStudio, Ollama, OpenWebUI, etc.
#
# Developer toolchains included based on audited ecosystem:
#   Languages:  Java, JavaScript/TypeScript, Python, Ruby, Go
#   Build tools: Maven, Gradle, npm, yarn, pip/uv, RubyGems, CocoaPods
#   Frameworks:  Spring Boot, React, Angular, Vue, Next.js, NestJS, Express, Django, Flask
#
# Build:   docker build -t jarvis-framework .
# Run:     docker compose up -d
# Shell:   docker compose exec jarvis bash
# Self-check: docker compose exec jarvis python3 Automation/jarvis-self-assess.py

# ════════════════════════════════════════════════════════════════
# Build ARGs — pin versions for reproducibility, override at build time
# ════════════════════════════════════════════════════════════════
ARG PYTHON_VERSION=3.13
ARG GO_VERSION=1.24.1
ARG NODE_VERSION=22
ARG JAVA_VERSION=21
ARG RUBY_VERSION=3.3

# ════════════════════════════════════════════════════════════════
# Stage 1: Base OS + system packages
# ════════════════════════════════════════════════════════════════
FROM python:${PYTHON_VERSION}-slim AS base

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl wget git jq unzip ca-certificates gnupg lsb-release \
    build-essential libffi-dev libssl-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

# ════════════════════════════════════════════════════════════════
# Stage 2: Language runtimes
# ════════════════════════════════════════════════════════════════
FROM base AS runtimes

# ── Go ────────────────────────────────────────────────────────
ARG GO_VERSION
RUN ARCH=$(dpkg --print-architecture) && \
    curl -fsSL "https://go.dev/dl/go${GO_VERSION}.linux-${ARCH}.tar.gz" \
    | tar -xz -C /usr/local
ENV PATH="/usr/local/go/bin:/root/go/bin:${PATH}"

# ── Node.js LTS ──────────────────────────────────────────────
ARG NODE_VERSION
RUN curl -fsSL https://deb.nodesource.com/setup_${NODE_VERSION}.x | bash - \
    && apt-get install -y nodejs \
    && corepack enable \
    && rm -rf /var/lib/apt/lists/*

# ── Java (Eclipse Temurin JDK) ────────────────────────────────
ARG JAVA_VERSION
RUN mkdir -p /etc/apt/keyrings && \
    curl -fsSL https://packages.adoptium.net/artifactory/api/gpg/key/public \
    | gpg --dearmor -o /etc/apt/keyrings/adoptium.gpg && \
    echo "deb [signed-by=/etc/apt/keyrings/adoptium.gpg] https://packages.adoptium.net/artifactory/deb $(lsb_release -cs) main" \
    > /etc/apt/sources.list.d/adoptium.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends temurin-${JAVA_VERSION}-jdk && \
    rm -rf /var/lib/apt/lists/*
RUN ln -s /usr/lib/jvm/temurin-*-jdk-* /usr/lib/jvm/java-home
ENV JAVA_HOME="/usr/lib/jvm/java-home"

# ── Maven + Gradle ────────────────────────────────────────────
ARG MAVEN_VERSION=3.9.9
ARG GRADLE_VERSION=8.12
RUN curl -fsSL "https://archive.apache.org/dist/maven/maven-3/${MAVEN_VERSION}/binaries/apache-maven-${MAVEN_VERSION}-bin.tar.gz" \
    | tar -xz -C /opt && \
    ln -s /opt/apache-maven-${MAVEN_VERSION}/bin/mvn /usr/local/bin/mvn
RUN curl -fsSL "https://services.gradle.org/distributions/gradle-${GRADLE_VERSION}-bin.zip" \
    -o /tmp/gradle.zip && \
    unzip -q /tmp/gradle.zip -d /opt && \
    ln -s /opt/gradle-${GRADLE_VERSION}/bin/gradle /usr/local/bin/gradle && \
    rm /tmp/gradle.zip

# ── Ruby ──────────────────────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    ruby ruby-dev ruby-bundler \
    && rm -rf /var/lib/apt/lists/*

# ── uv (Python package manager — replaces pip/pipx/venv) ─────
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# ════════════════════════════════════════════════════════════════
# Stage 3: Security tools (Rule 08 — 30 tools)
# ════════════════════════════════════════════════════════════════
FROM runtimes AS security-tools

# Go-based security tools
RUN go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest && \
    go install github.com/projectdiscovery/httpx/cmd/httpx@latest && \
    go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest && \
    go install github.com/anchore/grype/cmd/grype@latest && \
    go install github.com/anchore/syft/cmd/syft@latest

# Python-based security tools (pip — uv has seccomp issues in some Docker builds)
RUN pip install --no-cache-dir --break-system-packages \
    semgrep checkov detect-secrets

# Binary installs
RUN curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh \
    | sh -s -- -b /usr/local/bin

# gitleaks (pinned; uses x64/arm64 naming, not amd64)
ARG GITLEAKS_VERSION=8.30.0
RUN DPKG_ARCH=$(dpkg --print-architecture) && \
    case "$DPKG_ARCH" in amd64) GL_ARCH=x64;; arm64) GL_ARCH=arm64;; *) GL_ARCH=$DPKG_ARCH;; esac && \
    curl -sSfL "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_${GL_ARCH}.tar.gz" \
    | tar -xz -C /usr/local/bin gitleaks

# hadolint (pinned)
ARG HADOLINT_VERSION=2.14.0
RUN curl -sSfL -o /usr/local/bin/hadolint \
    "https://github.com/hadolint/hadolint/releases/download/v${HADOLINT_VERSION}/hadolint-Linux-x86_64" && \
    chmod +x /usr/local/bin/hadolint

# osv-scanner (pinned)
ARG OSV_SCANNER_VERSION=1.9.2
RUN ARCH=$(dpkg --print-architecture) && \
    curl -sSfL -o /usr/local/bin/osv-scanner \
    "https://github.com/google/osv-scanner/releases/download/v${OSV_SCANNER_VERSION}/osv-scanner_linux_${ARCH}" && \
    chmod +x /usr/local/bin/osv-scanner

# trufflehog
RUN curl -sSfL https://raw.githubusercontent.com/trufflesecurity/trufflehog/main/scripts/install.sh \
    | sh -s -- -b /usr/local/bin 2>/dev/null || true

# nmap
RUN apt-get update && apt-get install -y --no-install-recommends nmap && rm -rf /var/lib/apt/lists/*

# Node.js tools (Mermaid CLI — skip puppeteer postinstall to avoid Docker seccomp spawn issues)
ENV PUPPETEER_SKIP_DOWNLOAD=true
RUN npm install -g @mermaid-js/mermaid-cli --ignore-scripts && \
    npx puppeteer browsers install chromium 2>/dev/null || true

# ════════════════════════════════════════════════════════════════
# Stage 4: Final JARVIS image
# ════════════════════════════════════════════════════════════════
FROM security-tools AS jarvis

WORKDIR /jarvis

# ── Python deps via pip (uv has tokio/seccomp issues in Docker 29 buildkit) ──
COPY pyproject.toml uv.lock ./
COPY jarvis-common/ ./jarvis-common/
RUN pip install --no-cache-dir --break-system-packages \
    python-docx markdown markdown2 openpyxl pandas numpy matplotlib Pillow \
    PyYAML jsonschema requests playwright plotly kaleido jinja2 && \
    pip install --no-cache-dir --break-system-packages -e ./jarvis-common

# ── Framework source ──────────────────────────────────────────
COPY Automation/ ./Automation/
COPY jarvis-mcp-server/ ./jarvis-mcp-server/
COPY config/ ./config/
COPY .cursorrules CLAUDE.md ./

# ── MCP server deps ──────────────────────────────────────────
RUN cd jarvis-mcp-server && npm ci --omit=dev --unsafe-perm 2>/dev/null || npm install --omit=dev --unsafe-perm

# ── Mount points (user data is never baked in) ────────────────
RUN mkdir -p /projects /credentials /shared-outputs

# ── Tool version manifest (for self-assessment + regression) ──
RUN echo '{"built":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}' > /jarvis/.tool-manifest.json && \
    python3 --version >> /jarvis/.tool-manifest.json 2>&1 || true && \
    node --version >> /jarvis/.tool-manifest.json 2>&1 || true && \
    java --version >> /jarvis/.tool-manifest.json 2>&1 || true && \
    mvn --version 2>&1 | head -1 >> /jarvis/.tool-manifest.json || true && \
    gradle --version 2>&1 | head -2 >> /jarvis/.tool-manifest.json || true && \
    go version >> /jarvis/.tool-manifest.json 2>&1 || true && \
    ruby --version >> /jarvis/.tool-manifest.json 2>&1 || true

# ── Framework environment ─────────────────────────────────────
ENV JARVIS_ROOT=/jarvis \
    JARVIS_PROJECTS_ROOT=/projects \
    JARVIS_CONTAINER=1 \
    JARVIS_CONTAINER_RUNTIME=docker \
    PATH="/jarvis/.venv/bin:/root/.local/bin:${PATH}"

# ── Verify build ──────────────────────────────────────────────
RUN python3 -c "\
from jarvis_common.environment import detect_environment; \
e = detect_environment(); \
print(f'Platform: {e.platform.value}'); \
print(f'Container: {e.is_containerized}'); \
print(f'JARVIS root: {e.jarvis_root}'); \
print(f'Projects root: {e.projects_root}'); \
" && echo "=== JARVIS container built successfully ==="

ENTRYPOINT ["/bin/bash"]
