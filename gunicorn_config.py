import os

# Gunicorn 配置文件
# 用于生产环境运行 Flask 应用

# 工作进程数（通常设置为 CPU 核心数的 2-4 倍）
workers = int(os.environ.get("WORKERS", "4"))

# 绑定地址和端口（容器内需要绑定到0.0.0.0以允许外部访问）
# Koyeb 通过 PORT 环境变量指定端口
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"

# 请求超时时间（秒）
timeout = 120

# 保持连接时间（秒）
keepalive = 2

# 日志配置（使用标准输出以便容器日志采集）
accesslog = "-"
errorlog = "-"
loglevel = "info"

# 进程名称
proc_name = "systemteam"

# 最大并发连接数
max_requests = 1000
max_requests_jitter = 100