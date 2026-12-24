FROM docker.m.daocloud.io/library/python:3.13-slim
ENV UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple UV_HTTP_TIMEOUT=300 PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
RUN pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple
WORKDIR /app
COPY . .
RUN uv sync
EXPOSE 8000
CMD ["uv","run","uvicorn","main:app","--host","0.0.0.0","--port","8000"]
