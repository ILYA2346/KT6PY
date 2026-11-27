
import ssl
import certifi
import urllib.request
from lxml import etree
from html import escape
from datetime import datetime

URL = 'https://www.vedomosti.ru/rss/articles.xml'


def download(url):
    """Скачивание ленты с использованием сертификатов certifi."""
    context = ssl.create_default_context(cafile=certifi.where())
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, context=context) as response:
        return response.read()


def format_date(raw):
    """pubDate -> ДД.ММ.ГГГГ ЧЧ:ММ"""
    try:
        dt = datetime.strptime(raw.strip(), '%a, %d %b %Y %H:%M:%S %z')
        return dt.strftime('%d.%m.%Y %H:%M')
    except (ValueError, AttributeError):
        return raw or ''


def main():
    # 1. Скачивание RSS
    data = download(URL)

    # 2. Разбор XML через lxml.etree
    root = etree.fromstring(data)

    # 3. Пять последних новостей
    items = root.findall('channel/item')[:5]

    # 4. Сборка HTML по формату из задания
    lines = [
        '<!DOCTYPE html>',
        '<html lang="ru">',
        '<head>',
        '\t<meta charset="utf-8">',
        '\t<title>Последние новости</title>',
        '</head>',
        '<body>',
        '<h1>Последние новости</h1>',
        '<dl>',
    ]
    for item in items:
        title = (item.findtext('title') or '').strip()
        link = (item.findtext('link') or '').strip()
        pub_date = format_date(item.findtext('pubDate') or '')
        description = (item.findtext('description') or '').strip()
        lines.append('\t<dt>')
        lines.append("\t\t<a href='{}'>{}</a>".format(link, escape(title)))
        lines.append('\t\t({})'.format(escape(pub_date)))
        lines.append('\t</dt>')
        lines.append('\t\t<dd>{}</dd>'.format(escape(description)))
    lines.append('</dl>')
    lines.append('</body>')
    lines.append('</html>')

    with open('news.html', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print('Готово: news.html, новостей:', len(items))


if __name__ == '__main__':
    main()
