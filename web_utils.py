"""ПР5: первоначальная HTML-оболочка из Python."""

from html import escape


def page(title: str, content: str) -> str:
    return (
        '<!doctype html><html lang="ru"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{escape(title)} — Тропа</title>"
        '<link rel="stylesheet" href="/static/vendor/bootstrap.min.css">'
        '<link rel="stylesheet" href="/static/style.css"></head><body>'
        '<nav class="site-nav"><div class="container nav-inner">'
        '<a class="brand" href="/">тропа.</a>'
        '<a href="/routes/">Маршруты</a>'
        '<a href="/trips/">Походы</a></div></nav>'
        f'<main class="container py-5">{content}</main>'
        '<footer class="container">Учёт маршрутов для туризма · '
        "Баксаров Б.В. · ЭФБО-14-24</footer></body></html>"
    )
