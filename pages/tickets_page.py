"""工单列表页与「新建工单」弹窗。

两条原则：
1. 不写 sleep。等接口用 expect_response，等元素用 expect 的自动重试。
2. 检索走输入框回车，不走「查询」按钮 —— 那个按钮只在宽屏的筛选栏里，回车两种布局都通。
"""

import re

import config


class TicketListPage:
    def __init__(self, page):
        self.page = page
        self.search_input = page.get_by_placeholder("标题 / 单号 / 描述")
        self.create_button = page.get_by_role("button", name="新建工单", exact=True)

    def open(self):
        self.page.goto(f"{config.BASE_URL}/tickets")
        self.search_input.wait_for(state="visible")
        return self

    @property
    def visible_list(self):
        """当前布局下真正在用的列表容器：宽屏是表格，窄屏是卡片流。

        两套 DOM 同时存在、只靠 CSS 收起其中一个，所以取「可见的那个」，
        否则断言会打到被藏起来的那份上，永远绿。
        """
        if self.page.locator(".ticket-cards").is_visible():
            return self.page.locator(".ticket-cards")
        return self.page.locator(".el-table")

    def search(self, keyword: str):
        with self.page.expect_response(_is_page_request):
            self.search_input.fill(keyword)
            self.search_input.press("Enter")
        return self

    def create(self, title: str, description: str = "e2e 自动生成，请忽略") -> str:
        """填表提交，返回成功提示里的单号。提交后前端会跳到详情页。"""
        self.create_button.click()
        dialog = self.page.get_by_role("dialog")
        dialog.wait_for(state="visible")

        dialog.locator("input").first.fill(title)      # 标题（弹窗里第一个 input）
        dialog.locator("textarea").fill(description)   # 问题描述

        # 客户是 filterable 下拉：Element Plus 把 placeholder 渲染成 span 而不是 input 的
        # placeholder 属性，所以按 placeholder 找元素会扑空 —— 点第一个 .el-select 才稳
        dialog.locator(".el-select").first.click()
        option = self.page.locator(".el-select-dropdown__item:visible").first
        option.wait_for(state="visible")
        option.click()

        toast = self.page.locator(".el-message--success")
        with self.page.expect_response(_is_create_request):
            dialog.get_by_role("button", name="提交", exact=True).click()
        toast.wait_for(state="visible")
        match = re.search(r"WO-\d{8}-\d+", toast.inner_text())
        return match.group(0) if match else ""


def _is_page_request(response) -> bool:
    return "/api/tickets" in response.url and response.request.method == "GET"


def _is_create_request(response) -> bool:
    return re.search(r"/api/tickets/?$", response.url) is not None and response.request.method == "POST"
