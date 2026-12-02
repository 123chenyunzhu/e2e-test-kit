import re

from playwright.sync_api import expect

from pages.ticket_detail_page import TicketDetailPage
from pages.tickets_page import TicketListPage


def test_create_ticket_then_find_it_by_search(logged_in, unique):
    page = logged_in
    title = f"E2E-建单-{unique}"

    ticket_no = TicketListPage(page).open().create(title)

    # 提交成功的判据有三层：提示里的单号格式、跳转到详情页、详情页标题就是刚填的
    assert re.fullmatch(r"WO-\d{8}-\d+", ticket_no), f"没从提示里拿到单号：{ticket_no!r}"
    expect(page).to_have_url(re.compile(r"/tickets/\d+$"))
    expect(TicketDetailPage(page).title).to_contain_text(title)

    # 回到列表按标题检索：能搜到，且不是靠分页撞上的
    lst = TicketListPage(page).open().search(title)
    expect(lst.visible_list).to_contain_text(title)


def test_search_with_no_hit_shows_empty_state(logged_in, unique):
    page = logged_in
    lst = TicketListPage(page).open().search(f"不存在的关键字-{unique}")
    # 宽屏的空状态是表格自己的「暂无数据」，翻页器会写「共 0 条」；卡片流那句文案只在窄屏
    expect(page.locator(".el-table__row")).to_have_count(0)
    expect(page.locator(".table-footer")).to_contain_text("共 0 条")
