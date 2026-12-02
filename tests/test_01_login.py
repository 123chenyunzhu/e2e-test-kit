import re

import pytest
from playwright.sync_api import expect

import config


def test_login_lands_on_ticket_list(login, page):
    login.open().login(*config.ADMIN)
    expect(page).to_have_url(re.compile(r"/tickets"))
    expect(page.get_by_placeholder("标题 / 单号 / 描述")).to_be_visible()


def test_wrong_password_stays_on_login(login, page):
    login.open().login(config.ADMIN[0], "definitely-wrong")
    toast = page.locator(".el-message--error")
    toast.wait_for(state="visible")
    expect(page).to_have_url(re.compile(r"/login"))
    # 没登进去就不该留下 token，否则下一次打开会直接跳过登录页
    assert page.evaluate("localStorage.getItem('wo_token')") in (None, "")
