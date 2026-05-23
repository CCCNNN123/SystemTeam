# Gunicorn 配置文件
# 用于生产环境运行 Flask 应用

# 工作进程数（通常设置为 CPU 核心数的 2-4 倍）
workers = 4

# 绑定地址和端口（使用本地端口，由 Nginx 反向代理）
bind = "127.0.0.1:8000"

# 请求超时时间（秒）
timeout = 120

# 保持连接时间（秒）
keepalive = 2

# 日志配置
accesslog = "/var/log/gunicorn/access.log"
errorlog = "/var/log/gunicorn/error.log"
loglevel = "info"

# 进程名称
proc_name = "systemteam"

# 最大并发连接数
max_requests = 1000
max_requests_jitter = 100