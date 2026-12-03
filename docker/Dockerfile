FROM eclipse-temurin:17-jdk-alpine

# Runtime image
ENV LC_CTYPE=en_US.UTF-8

# User and runtime packages
RUN addgroup -S dtcgroup \
    && adduser -S dtcuser -G dtcgroup

RUN apk add --no-cache \
    bash \
    build-base \
    curl \
    wget \
    zip \
    unzip \
    git \
    graphviz \
    rsvg-convert \
    python3 \
    py3-docutils \
    ruby \
    ruby-dev \
    py-pygments \
    yaml-dev \
    ttf-dejavu \
    nodejs \
    npm

# Pandoc (official Linux amd64 release)
ARG PANDOC_VERSION=3.14
RUN curl -fsSL \
        "https://github.com/jgm/pandoc/releases/download/${PANDOC_VERSION}/pandoc-${PANDOC_VERSION}-linux-amd64.tar.gz" \
        -o /tmp/pandoc.tar.gz \
    && tar -xzf /tmp/pandoc.tar.gz -C /opt \
    && rm -f /tmp/pandoc.tar.gz
ENV PATH="/opt/pandoc-${PANDOC_VERSION}/bin:${PATH}"
RUN pandoc --version
# Pandoc uses this to embed PNG fallbacks for SVG images in DOCX.
RUN rsvg-convert --version

RUN npm install --global yarn \
    && npm cache clean --force


# Ruby support for Asciidoctor
RUN gem update --system \
    && gem install rdoc --no-document \
    && gem install pygments.rb --no-document

# Java and Chromium for docToolchain and Puppeteer
ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium
ENV CHROME_BIN=/usr/bin/chromium
ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true

COPY install-dependencies.sh /tmp/install-dependencies.sh
RUN chmod 755 /tmp/install-dependencies.sh \
    && /bin/sh /tmp/install-dependencies.sh \
    && rm -f /tmp/install-dependencies.sh

# Puppeteer config is stored at /, so update it while still running as root.
COPY puppeteer-config.json /puppeteer-config.json
RUN sed -i 's#/usr/bin/chromium-browser#/usr/bin/chromium#' /puppeteer-config.json

# User setup and helper scripts
USER dtcuser
WORKDIR /home/dtcuser
ENV HOME=/home/dtcuser

COPY mmdc.sh /var/mmdc
RUN cp /var/mmdc /home/dtcuser/mmdc \
    && chmod 755 /home/dtcuser/mmdc

COPY bytefield-svg.sh /var/bytefield-svg
RUN tr -d '\r' < /var/bytefield-svg > /home/dtcuser/bytefield-svg \
    && chmod 755 /home/dtcuser/bytefield-svg

# Mermaid CLI
ARG VERSION=latest
RUN yarn add @mermaid-js/mermaid-cli@${VERSION} \
    && yarn cache clean \
    && rm -rf /home/dtcuser/.cache/yarn /home/dtcuser/.cache/puppeteer

# Bytefield SVG
RUN npm install bytefield-svg \
    && npm cache clean --force \
    && rm -rf /home/dtcuser/.npm

ENV GRADLE_USER_HOME=/home/dtcuser/.gradle

# docToolchain
ARG DTC_VERSION=v3.5.0
RUN curl -fsSL \
        "https://github.com/docToolchain/docToolchain/releases/download/${DTC_VERSION}/docToolchain-${DTC_VERSION#v}.zip" \
        -o /tmp/docToolchain.zip \
    && unzip /tmp/docToolchain.zip -d /tmp \
    && rm -f /tmp/docToolchain.zip \
    && mv "/tmp/docToolchain-${DTC_VERSION#v}" /home/dtcuser/docToolchain

WORKDIR /home/dtcuser/docToolchain
RUN cp template_config/Config.groovy . \
    && umask g+w \
    && chmod +x gradlew \
    && ./gradlew --no-daemon downloadDependencies \
    && rm -rf "${GRADLE_USER_HOME}/daemon" \
    && chmod -R o=u "${GRADLE_USER_HOME}" \
    && chmod -R g=u "${GRADLE_USER_HOME}" \
    && chmod -R o=u "${HOME}"

ENV PATH="/home/dtcuser/docToolchain/bin:${PATH}"
ENV PATH="/home/dtcuser:${PATH}"

# Project directory
USER dtcuser
WORKDIR /project
VOLUME ["/project"]
ENTRYPOINT ["/bin/bash"]
