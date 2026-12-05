# Stalwart 1.0.1 (the official image, pinned by digest) with oxemail's logo in the calendar e-mails.
# Stalwart attaches its own logo to every invitation and alarm it sends, and only its enterprise edition
# can change it. logo/patch_logo.py swaps the logo bytes inside the binary (same length, no rebuild).
# See logo/README.md for the AGPL notes. Everything else (user, entrypoint, volumes, ports) is the
# official image's.
ARG STALWART_IMAGE=stalwartlabs/stalwart@sha256:b9da4df8b4efc06bc926dd6e990bdeb0ad7b9261a7c3893d74b0461a00bb389b

FROM ${STALWART_IMAGE} AS upstream

FROM python:3.13-slim AS patch
COPY --from=upstream /usr/local/bin/stalwart /work/stalwart
COPY logo/patch_logo.py logo/oxemail-logo.png /work/
RUN python3 -I /work/patch_logo.py /work/stalwart /work/oxemail-logo.png

FROM ${STALWART_IMAGE}
COPY --from=patch /work/stalwart /usr/local/bin/stalwart
