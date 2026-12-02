"""登录页。定位器只写在这里，用例里只出现「登录」这种业务动作。"""

import config


class LoginPage:
    def __init__(self, page):
        self.page = page
        self.username = page.locator('input[autocomplete="username"]')
        self.password = page.locator('input[type="password"]')
        self.submit = page.get_by_role("button", name="登录", exact=True)
        self.error = page.locator(".el-form-item__error")

    def open(self):
        self.page.goto(f"{config.BASE_URL}/login")
        return self

    def login(self, username: str, password: str):
        self.username.fill(username)
        self.password.fill(password)
        self.submit.click()
        return self
