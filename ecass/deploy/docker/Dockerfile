# syntax=docker/dockerfile:1
# E-CASS Tryton 8.0 LTS production image.
# Build context: the ecass/ directory (see deploy/compose.yml).

ARG PYTHON_VERSION=3.13

# --- Stage 1: released Sao web client (pre-built dist from npm) -------------
# The npm tarball does not bundle its runtime libraries (jQuery, Bootstrap,
# d3...): index.html loads them from node_modules/, so install them here
# (--legacy-peer-deps as in the Tryton docs: the conflict is in a dev-only
# Grunt plugin that is not installed).
FROM node:22-alpine AS sao
ARG SAO_VERSION=8.0.15
WORKDIR /build
RUN npm pack "tryton-sao@${SAO_VERSION}" --silent \
    && mkdir sao && tar xzf tryton-sao-*.tgz -C sao --strip-components=1 \
    && rm -rf sao/tests sao/*.md \
    && cd sao && npm install --omit=dev --legacy-peer-deps --ignore-scripts --no-audit --no-fund --silent \
    && test -f node_modules/jquery/dist/jquery.js \
    && mkdir runtime_modules \
    && for m in billboard.js bootstrap d3 fullcalendar gettext.js jquery moment \
                mousetrap papaparse sortablejs; do \
         cp -r "node_modules/$m" runtime_modules/; done \
    && rm -rf node_modules && mv runtime_modules node_modules
# Only the 10 libraries index.html/dist load are kept: sao's package.json also
# lists build tools (grunt, glob...) as dependencies; they are never loaded by
# the browser and would otherwise be published under the web root.

# --- Stage 2: runtime -------------------------------------------------------
FROM python:${PYTHON_VERSION}-slim AS runtime
ARG WITH_LIBREOFFICE=1
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TRYTOND_CONFIG=/etc/trytond/trytond.conf

RUN apt-get update \
    && apt-get install -y --no-install-recommends tini ca-certificates \
    && if [ "$WITH_LIBREOFFICE" = "1" ]; then \
         apt-get install -y --no-install-recommends \
           libreoffice-writer-nogui libreoffice-calc-nogui fonts-dejavu-core; \
       fi \
    && rm -rf /var/lib/apt/lists/*

# Security updates for the Debian base (kept as a separate, small layer so it
# can be refreshed by rebuilding with --no-cache or --pull).
RUN apt-get update && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY deploy/docker/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt && rm /tmp/requirements.txt
# Patched transitive/tooling packages (Trivy findings, Dec 2026); compatible
# minor/patch releases only.
COPY deploy/docker/security-constraints.txt /tmp/security-constraints.txt
RUN pip install --upgrade -r /tmp/security-constraints.txt \
    && rm /tmp/security-constraints.txt \
    && pip check \
    && pip freeze > /opt/ecass-pip-freeze.txt \
    && python -m pip uninstall -y pip
# pip itself is removed from the runtime image: it is only needed at build
# time and vendors its own (older) urllib3/msgpack/setuptools copies.

# E-CASS controls module, installed as a Tryton module
COPY modules/ecass_controls /tmp/ecass_controls
RUN MODDIR="$(python -c 'import os, trytond.modules as m; print(os.path.dirname(m.__file__))')" \
    && cp -r /tmp/ecass_controls "$MODDIR/ecass_controls" \
    && rm -rf /tmp/ecass_controls "$MODDIR/ecass_controls/tests"

COPY --from=sao /build/sao /opt/sao
COPY deploy/config/trytond.conf /etc/trytond/trytond.conf
COPY deploy/config/forbidden_passwords.txt /etc/trytond/forbidden_passwords.txt
COPY deploy/config/modules.txt /etc/trytond/modules.txt
COPY deploy/docker/entrypoint.sh /usr/local/bin/ecass-entrypoint
COPY scripts/_tryton.py scripts/setup_roles_and_controls.py /opt/ecass/scripts/

RUN groupadd --system --gid 1000 tryton \
    && useradd --system --uid 1000 --gid tryton --home /var/lib/trytond tryton \
    && mkdir -p /var/lib/trytond \
    && chown tryton:tryton /var/lib/trytond \
    && chmod 0755 /usr/local/bin/ecass-entrypoint

USER tryton
WORKDIR /var/lib/trytond
EXPOSE 8000
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/ecass-entrypoint"]
CMD ["web"]
