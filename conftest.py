"""UI 层公共夹具：一个浏览器（session）+ 每个用例一个干净上下文（function）。

刻意不装 pytest-playwright 插件：那套夹具把 context 的生命周期藏起来了，出问题时很难查。
这里自己管，失败时顺手截图，行为一眼看得见。
"""

import re
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

import config
from pages.login_page import LoginPage
from reporting import Reporter

ARTIFACTS = Path(__file__).resolve().parent / "artifacts"
REPORTER = Reporter()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        options = {"headless": config.HEADLESS, "slow_mo": config.SLOW_MO}
        if config.BROWSER_CHANNEL:
            options["channel"] = config.BROWSER_CHANNEL
        browser = p.chromium.launch(**options)
        yield browser
        browser.close()


@pytest.fixture
def context(browser):
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 900},
        locale="zh-CN",
        timezone_id="Asia/Shanghai",
    )
    ctx.set_default_timeout(10_000)   # 不写 sleep，所有等待交给 expect 的自动重试
    yield ctx
    ctx.close()


@pytest.fixture
def page(context):
    return context.new_page()


@pytest.fixture
def login(page):
    return LoginPage(page)


@pytest.fixture
def logged_in(page):
    """登录后的 page。绝大多数用例从这里开始，登录本身只在 test_login 里验。"""
    LoginPage(page).open().login_ok(*config.ADMIN)
    expect(page).to_have_url(re.compile(r"/tickets"))
    return page


@pytest.fixture
def unique():
    """每个用例自己造数据，不依赖库里已有的工单。"""
    return uuid.uuid4().hex[:8]


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    REPORTER.record(report)
    if report.when != "call" or not report.failed:
        return
    page = item.funcargs.get("page") or item.funcargs.get("logged_in")
    if page is None:
        return
    ARTIFACTS.mkdir(exist_ok=True)
    path = ARTIFACTS / f"{item.name}.png"
    try:
        page.screenshot(path=str(path), full_page=True)
        report.sections.append(("截图", str(path)))
    except Exception:  # 页面已经崩了就别再盖掉原始错误
        pass


def pytest_sessionfinish(session, exitstatus):
    """收尾时才写 summary / 注解：这时所有用例都已跑完，与 shell 的退出码无关。"""
    REPORTER.finish()
