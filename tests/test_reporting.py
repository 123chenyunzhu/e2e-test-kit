"""汇报模块自己的用例：纯 Python，不开浏览器。

为什么要测它：它决定「CI 上失败时你到底看得见什么」。这段逻辑要是静默失效，
表现是「用例红了但没有任何提示」，比用例本身红更难查。
"""

from reporting import Reporter


class FakeReport:
    """只带 Reporter 用到的字段，不依赖 pytest 的 Report 实现细节。"""

    def __init__(self, nodeid, when="call", passed=False, failed=False, skipped=False,
                 location=("tests/test_x.py", 9, "test_x"), text=""):
        self.nodeid = nodeid
        self.when = when
        self.passed = passed
        self.failed = failed
        self.skipped = skipped
        self.location = location
        self.longreprtext = text


def test_reporter_writes_summary_and_error_annotations(tmp_path, monkeypatch, capsys):
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("GITHUB_ACTIONS", "true")

    reporter = Reporter()
    reporter.record(FakeReport("tests/test_a.py::test_ok", passed=True))
    reporter.record(FakeReport("tests/test_a.py::test_skip", skipped=True))
    reporter.record(FakeReport(
        "tests/test_b.py::test_bad", failed=True,
        location=("tests/test_b.py", 21, "test_bad"),
        text="E   AssertionError: Locator expected to have text '待受理'",
    ))
    # setup 阶段炸的也要算失败，否则夹具挂了会被当成「0 失败」
    reporter.record(FakeReport("tests/test_c.py::test_setup", when="setup", failed=True))
    reporter.finish()

    body = summary.read_text(encoding="utf-8")
    assert "1 passed / 2 failed / 1 skipped" in body
    assert "tests/test_b.py:22" in body            # 行号 0 基转 1 基
    assert "待受理" in body

    out = capsys.readouterr().out
    assert "::error file=tests/test_b.py,line=22::" in out
    assert "::error file=tests/test_x.py,line=10::" in out


def test_reporter_is_silent_without_ci_env(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)

    reporter = Reporter()
    reporter.record(FakeReport("tests/test_a.py::test_ok", passed=True))
    reporter.record(FakeReport("tests/test_a.py::test_bad", failed=True))
    reporter.finish()   # 本地跑不该写文件，也不该往 stdout 灌 ::error::

    assert capsys.readouterr().out == ""
    assert list(tmp_path.iterdir()) == []
