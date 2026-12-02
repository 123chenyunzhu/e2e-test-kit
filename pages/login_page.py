"""登录页。定位器只写在这里，用例里只出现「登录」这种业务动作。"""

import re

import config


class LoginPage:
    def __init__(self, page):
        self.page = page
        self.username = page.locator('input[autocomplete="username"]')
        self.password = page.locator('input[type="password"]')
        self.submit = page.get_by_role("button", name="登录", exact=True)

    def open(self):
        self.page.goto(f"{config.BASE_URL}/login")
        return self

    def login(self, username: str, password: str):
        """点登录并等登录接口回来。不等这一下，后面马上 goto 会和前端跳转抢跑。"""
        with self.page.expect_response(
            lambda r: "/api/auth/login" in r.url and r.request.method == "POST"
        ):
            self.username.fill(username)
            self.password.fill(password)
            self.submit.click()
        return self

    def login_ok(self, username: str, password: str):
        """登录成功的路径：等真正落到列表页再返回，供后续动作使用。"""
        self.login(username, password)
        self.page.wait_for_url(re.compile(r"/tickets"))
        return self
