"""工单详情页：状态标签、动作按钮，以及动作背后的两个弹窗（指派 / 填结论 + 确认框）。"""

import re

from playwright.sync_api import expect

import config


class TicketDetailPage:
    def __init__(self, page):
        self.page = page
        self.title = page.locator("h2").first
        # 布局头部也有 el-tag（当前登录人的角色，「管理员」），必须收窄到标题右侧那组
        self.status_tag = page.locator(".head .tags .el-tag").first
        self.actions = page.locator(".detail-actions button")

    def open(self, ticket_id: int | str):
        self.page.goto(f"{config.BASE_URL}/tickets/{ticket_id}")
        expect(self.page).to_have_url(re.compile(r"/tickets/\d+$"))
        return self

    def action(self, label: str):
        self.page.get_by_role("button", name=label, exact=True).click()
        return self

    def assign_to_first_staff(self):
        """「受理」对管理员是「指派处理人」弹窗，选第一个处理人再确定。"""
        dialog = self.page.get_by_role("dialog")
        dialog.wait_for(state="visible")
        dialog.locator(".el-select").first.click()   # placeholder 在 span 上，按 select 点更稳
        option = self.page.locator(".el-select-dropdown__item:visible").first
        option.wait_for(state="visible")
        option.click()
        with self.page.expect_response(lambda r: "/assign" in r.url and r.request.method == "POST"):
            dialog.get_by_role("button", name="确定", exact=True).click()
        return self

    def submit_resolution(self, text: str):
        dialog = self.page.get_by_role("dialog")
        dialog.wait_for(state="visible")
        dialog.locator("textarea").first.fill(text)
        with self.page.expect_response(lambda r: "/transitions" in r.url and r.request.method == "POST"):
            dialog.get_by_role("button", name="确定", exact=True).click()
        return self

    def confirm_box(self):
        """验收通过会弹 ElMessageBox，确认按钮在 .el-message-box 里。"""
        box = self.page.locator(".el-message-box")
        box.wait_for(state="visible")
        with self.page.expect_response(lambda r: "/transitions" in r.url and r.request.method == "POST"):
            box.locator(".el-button--primary").click()
        return self
