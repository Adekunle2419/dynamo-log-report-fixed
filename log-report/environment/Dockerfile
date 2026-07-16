FROM python:3.13-slim-bookworm@sha256:fcbd8dfc2605ba7c2eca646846c5e892b2931e41f6227985154a596f26ab8ed7

# This task runs in canonical TB2 single-image mode: Harbor overlays tests/
# onto this same image at verify time, so the verifier's dependencies must
# be baked in here too (tests/test.sh installs nothing at verify time).
RUN pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5

WORKDIR /app

# Agent-visible input.
COPY data/access.log /app/access.log

# Read-only reference copy for the verifier only (not documented to the
# agent). tests/test_outputs.py recomputes the expected report from this
# copy instead of a hardcoded constant, so grading stays correct even if
# /app/access.log is edited or deleted.
COPY data/access.log /opt/verifier/access.log
