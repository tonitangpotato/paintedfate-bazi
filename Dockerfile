# Build: docker build -t paintedfate-bazi .
# Run:   docker run --rm -i --network none paintedfate-bazi
FROM python:3.12-slim AS build
WORKDIR /src
COPY pyproject.toml README.md LICENSE NOTICE SOURCES.md ./
COPY paintedfate_bazi/ ./paintedfate_bazi/
RUN python -m venv /opt/venv && /opt/venv/bin/python -m pip install --no-cache-dir .

FROM python:3.12-slim
COPY --from=build /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
WORKDIR /tmp
USER 65532:65532
# Check the installed package and bundled classical texts outside the source tree.
RUN python -c "from paintedfate_bazi.server import main; from paintedfate_bazi import search_classics; assert search_classics('月令论')" && command -v paintedfate-bazi
CMD ["paintedfate-bazi"]
