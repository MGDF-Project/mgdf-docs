FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Doxygen + Graphviz: necessary for the mkdoxy to generate the API reference.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        doxygen \
        graphviz \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace/mgdf-docs

# Only the requirements are copied to the image — the rest of the code comes via volume mount
# (allows for hot-reload during development).
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

# -a 0.0.0.0:8000 is obligatory inside the container; the default of mkdocs is
# 127.0.0.1:8000, which is not accessible from outside the container.
CMD ["mkdocs", "serve", "-a", "0.0.0.0:8000"]