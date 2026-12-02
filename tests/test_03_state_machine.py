from playwright.sync_api import expect

from pages.ticket_detail_page import TicketDetailPage
from pages.tickets_page import TicketListPage


def test_ticket_walks_the_whole_state_machine(logged_in, unique):
    """待受理 → 处理中 → 待确认 → 已关闭。

    每一步都断言状态标签，而不是只断言「点了没报错」——状态机跑错方向时，
    只点不看的用例照样绿。
    """
    page = logged_in
    title = f"E2E-状态机-{unique}"
    TicketListPage(page).open().create(title)

    detail = TicketDetailPage(page)
    expect(detail.status_tag).to_have_text("待受理")

    detail.action("受理").assign_to_first_staff()
    expect(detail.status_tag).to_have_text("处理中")

    detail.action("提交处理结论").submit_resolution("更换网线后复测正常，链路恢复")
    expect(detail.status_tag).to_have_text("待确认")

    detail.action("验收通过").confirm_box()
    expect(detail.status_tag).to_have_text("已关闭")

    # 已关闭是终态：管理员只剩「重开」一个口子，受理/提交结论都该消失
    expect(detail.actions).to_have_text(["重开"])
