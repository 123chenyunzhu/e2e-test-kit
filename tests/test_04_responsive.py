"""窄屏（504×714）走的是卡片流，不是表格。

这套布局是 CSS 控制的（`.only-desktop` / `.only-mobile`），DOM 里两套都在，
所以断言必须用「可见性」而不是「存不存在」—— 这正是这类用例最容易写错的地方。
"""

import re

from playwright.sync_api import expect

import config
from pages.login_page import LoginPage
from pages.tickets_page import TicketListPage


def test_narrow_viewport_renders_card_list(page):
    page.set_viewport_size({"width": 504, "height": 714})
    LoginPage(page).open().login_ok(*config.ADMIN)
    expect(page).to_have_url(re.compile(r"/tickets"))

    lst = TicketListPage(page).open()
    expect(page.locator(".el-table")).to_be_hidden()       # 宽屏表格应该收起来
    expect(page.locator(".ticket-cards")).to_be_visible()   # 卡片流顶上来
    expect(lst.create_button).to_be_visible()               # 关键操作在窄屏也够得着


def test_wide_viewport_renders_table(page):
    LoginPage(page).open().login_ok(*config.ADMIN)
    lst = TicketListPage(page).open()
    expect(page.locator(".el-table")).to_be_visible()
    expect(page.locator(".ticket-cards")).to_be_hidden()
    expect(lst.search_input).to_be_visible()
