# 第五阶段 · 阶段项目 · Task 5 — Dockerfile
#
# 目标：api / worker / beat / migrate 四个服务共用这一个镜像，
#       区别只在 docker-compose.yml 里的 command。
#
# TODO：按顺序写 6 条指令
#
#   1. FROM     基础镜像 python:3.12-slim
#   2. WORKDIR  容器内工作目录 /app
#   3. COPY     先只拷 requirements.txt 到当前目录
#   4. RUN      pip install --no-cache-dir -r requirements.txt
#   5. COPY     再拷其余代码（源写 .，目标写 .）
#   6. CMD      JSON 数组形式启动 uvicorn：
#               ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
#
# 提醒：5 必须排在 4 后面。反过来的话，改一行代码就会触发 pip 重新安装，
#       层缓存全失效（学习项 21 实测 0.0s vs 17.7s）。
#
# 写完后从本目录执行：docker compose up -d --build

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]