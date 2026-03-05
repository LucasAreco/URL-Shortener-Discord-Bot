FROM python:3.12-slim AS base
WORKDIR /app
COPY pyproject.toml .
COPY core/ ./core/
RUN pip install -e .


FROM base AS creator_api 
COPY creator_api/ ./creator_api/
EXPOSE 8001


FROM base AS redirect_server
COPY redirect_server/ ./redirect_server/
EXPOSE 80


FROM base AS discord_bot
COPY bot.py . 
EXPOSE 80
EXPOSE 8001