"""鉴权与角色边界：没登录进不去，非管理员进不去用户管理页。

接口层已经在 api-test-kit 里验过 token 失效，这里验的是「前端路由会不会把人挡在门外」——
两条防线任何一条漏了，用户都能看到不该看的页面。
"""

import re

from playwright.sync_api import expect

import config
from pages.login_page import LoginPage


def test_anonymous_is_redirected_to_login(page):
    page.goto(f"{config.BASE_URL}/tickets")
    expect(page).to_have_url(re.compile(r"/login"))
    # 拦住的同时要记住原本想去哪，登录后能跳回去
    assert "redirect=%2Ftickets" in page.url or "redirect=/tickets" in page.url


def test_employee_cannot_open_user_admin_page(page):
    LoginPage(page).open().login_ok(*config.EMPLOYEE)
    expect(page).to_have_url(re.compile(r"/tickets"))

    page.goto(f"{config.BASE_URL}/users")
    expect(page).to_have_url(re.compile(r"/tickets"))
