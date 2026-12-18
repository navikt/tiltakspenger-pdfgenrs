# Testrunner for run-tests.py — all verifisering skjer i denne containeren, ikke på utviklermaskinen.
# Digest-pinnet, så referansen er uforanderlig: en tagg kan flyttes, en digest kan ikke.
# Dependabot bumper tagg og digest sammen.
FROM python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d

RUN pip install --no-cache-dir pypdfium2 pillow
