from app.agents.common import make_signal, top_categories


def test_top_categories():
    signals = [
        make_signal("a", "产品使用不足", 10, "x"),
        make_signal("b", "服务体验差", 20, "y"),
        make_signal("c", "产品使用不足", 15, "z"),
    ]
    assert top_categories(signals)[0] == "产品使用不足"
