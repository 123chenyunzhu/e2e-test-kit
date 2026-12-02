"""把「用例结果」翻译成 GitHub Actions 能看的东西：step summary + 失败注解。

为什么不写在 workflow 的 shell 里：那段 `pytest | tee` 一旦返回非 0，bash 的
`-e` 就让脚本直接停下，写在它后面的 summary / `::error::` 永远跑不到（`set +e`
能解，但改 workflow 需要额外权限）。而 pytest 进程自己一定会走到 sessionfinish，
所以把汇报放在这里：**结果对不对，不取决于 CI 的退出码怎么传递**。

本地跑（没有 GITHUB_* 环境变量）时这里全是空转，不产生任何副作用。
"""

import os

SUMMARY_ENV = "GITHUB_STEP_SUMMARY"
ACTIONS_ENV = "GITHUB_ACTIONS"


class Reporter:
    """收集每条用例的结果，结束时一次性输出。接口只有两个：record / finish。"""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.failures = []   # [(nodeid, 文件, 行号, 原因)]

    def record(self, report):
        if report.when == "call":
            if report.failed:
                self._fail(report, "断言失败")
            elif report.skipped:
                self.skipped += 1
            elif report.passed:
                self.passed += 1
        elif report.failed:
            # setup / teardown 里炸的（夹具挂了、浏览器没起来）也算失败，否则会漏报
            self._fail(report, f"{report.when} 阶段异常")

    def _fail(self, report, kind):
        self.failed += 1
        file, line, _ = report.location
        tail = (report.longreprtext.strip().splitlines() or [""])[-1]
        self.failures.append((report.nodeid, file, line + 1, f"{kind}：{tail[:300]}"))

    def finish(self):
        if not (self.passed or self.failed or self.skipped):
            return
        summary = os.environ.get(SUMMARY_ENV)
        if summary:
            self._write_summary(summary)
        if os.environ.get(ACTIONS_ENV) == "true" and self.failures:
            # pytest 的进度行（"F  [100%]"）不带换行，直接 print 注解会粘在它后面，
            # 而 GitHub 只认「行首」的工作流命令 —— 所以先空一行把上一行断开
            print()
            for _, file, line, message in self.failures:
                print(f"::error file={file},line={line}::{message}")

    def _write_summary(self, path):
        total = self.passed + self.failed + self.skipped
        lines = [
            "### UI 用例结果",
            "",
            f"**{self.passed} passed / {self.failed} failed / {self.skipped} skipped**（共 {total} 条）",
            "",
        ]
        if self.failures:
            lines += ["| 用例 | 位置 | 原因 |", "| --- | --- | --- |"]
            for nodeid, file, line, message in self.failures:
                lines.append(f"| `{nodeid}` | {file}:{line} | {message} |")
        else:
            lines.append("全部通过。")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
