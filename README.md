# e2e-test-kit

![e2e](https://github.com/123chenyunzhu/e2e-test-kit/actions/workflows/e2e.yml/badge.svg)

UI 自动化套件，被测对象是 [workorder-platform](https://github.com/123chenyunzhu/workorder-platform) 的 Vue 3 前端（工单与客户管理后台）。

Playwright 驱动真实浏览器点页面，断言落在**用户能看见的东西**上：提交后跳没跳详情页、状态标签是不是变了、窄屏是不是换成了卡片流。

补的是自动化的最后一层：接口测试证明服务守规矩，性能测试证明扛得住，UI 层证明**用户真的点得动**。

---

## 1. 覆盖什么

| 文件 | 场景 | 断言点 |
|---|---|---|
| `test_01_login.py` | 正确账号登录 / 密码错误 | 跳转 `/tickets`；错误时留在登录页且不落 token |
| `test_02_create_and_search.py` | 建单 → 详情 → 按标题检索；搜不到时的空状态 | 提示里的单号格式、详情页标题、检索结果命中 |
| `test_03_state_machine.py` | 待受理 → 处理中 → 待确认 → 已关闭 | 每一步的状态标签；关单后管理员只剩「重开」一个动作 |
| `test_04_responsive.py` | 1440 表格态 / 504 卡片态 | 两套布局各自的可见性 |
| `test_05_access_control.py` | 未登录访问受保护页 / 报单人访问用户管理 | 重定向到 `/login` 并带上 `redirect`；非管理员被赶回列表 |

这几条挑的都是「接口测试测不到、只有真点页面才发现」的地方：状态机方向错了接口照样返 200，窄屏少一个按钮 Postman 也看不出来。

## 2. 怎么跑

被测系统要先起起来（后端 8080、前端 5173）：

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
# 本机网络装不动 chromium 时，用系统自带的 Edge/Chrome，省掉一次下载
.venv/Scripts/python -m pytest -q          # 默认 PW_CHANNEL=msedge
```

CI 里把 `PW_CHANNEL` 置空，用 `playwright install chromium` 装好的浏览器：

```bash
python -m playwright install --with-deps chromium
PW_CHANNEL= python -m pytest -q
```

常用环境变量：`BASE_URL`（默认 `http://localhost:5173`）、`PW_CHANNEL`、`PW_HEADLESS`、`PW_SLOW_MO`、`ADMIN_USER/ADMIN_PASS`、`EMP_USER/EMP_PASS`。

## 3. CI

`.github/workflows/e2e.yml`：起 MySQL 服务 → 克隆被测系统、Maven 打包起后端 → `npm ci` 起前端 → 装 Playwright chromium → 跑用例。push 到 `main` 或 `ci/**` 都会触发，同一分支的新推送会取消旧的一轮。

实测（GitHub 托管 runner，ubuntu-latest）：**9 条用例 16 秒跑完，整轮 job 约 2 分钟**——大头是 Maven 打包和 `npm ci`，不是浏览器。

失败时做两件事：失败用例的截图落到 `artifacts/`，连同 `pytest.log` 一起作为 artifact 上传——run 页面点开就能下载，不用重跑复现。

## 4. 几个刻意的取舍

- **不装 pytest-playwright 插件**：它把 context 的生命周期藏在夹具里，出问题难定位。这里自己在 `conftest.py` 里管浏览器和上下文，失败截图也是一行 hook。
- **不写 `sleep`**：等接口用 `expect_response`，等元素用 `expect` 的自动重试。加 sleep 的用例在快机器上白等、在慢机器上照样偶发失败。
- **检索走回车不走「查询」按钮**：那个按钮只在宽屏筛选栏里，回车两种布局都通，用例因此不用为布局分叉。
- **断言可见性而不是存在性**：`.only-desktop` / `.only-mobile` 两套 DOM 同时存在，用 CSS 控制显隐，`to_have_count(0)` 这种写法会永远通过、也永远测不到问题。

## 5. 目录

```
config.py              被测地址与账号，全部走环境变量
conftest.py            浏览器/上下文夹具 + 失败截图
pages/                 Page Object：登录页、列表页+建单弹窗、详情页+动作弹窗
tests/                 5 个文件、7 条用例
.github/workflows/     e2e.yml
```
