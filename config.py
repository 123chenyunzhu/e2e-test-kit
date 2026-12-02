"""被测系统地址与账号，全部走环境变量，默认值对齐本地 dev。

默认 channel=msedge：直接驱动系统里已经装好的 Edge，省掉 playwright 那 150 MB 的浏览器下载，
在这台网络不稳定的机器上是唯一能跑起来的方式。CI 里把 PW_CHANNEL 置空，用 runner 自带的 chromium。
"""

import os

BASE_URL = os.getenv("BASE_URL", "http://localhost:5173").rstrip("/")
BROWSER_CHANNEL = os.getenv("PW_CHANNEL", "msedge") or None
HEADLESS = os.getenv("PW_HEADLESS", "1") != "0"
SLOW_MO = int(os.getenv("PW_SLOW_MO", "0"))

ADMIN = (os.getenv("ADMIN_USER", "admin"), os.getenv("ADMIN_PASS", "Admin@123"))
EMPLOYEE = (os.getenv("EMP_USER", "employee1"), os.getenv("EMP_PASS", "Emp@123"))
AGENT = (os.getenv("AGENT_USER", "agent1"), os.getenv("AGENT_PASS", "Agent@123"))
