"""离线核对同目录的 @poteto 年度索引、时间边界与阅读入口。"""
import csv
import json
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

# CSV 与页面可以一起复制到其他目录，核验始终使用脚本所在位置。
BASE = Path(__file__).resolve().parent
BEIJING = timezone(timedelta(hours=8))
# 每日新增继续保留首批资料，禁止把未来的帖子写入归档。
START_DATE = '2025-12-11'
CHECKED_AT = datetime.now(BEIJING).isoformat(timespec='seconds')

# 用首次核实的作者 ID 集合检查长文存续，允许后续新增。
ORIGINAL_ARTICLES = {
    '2123159537016533493', '2103571281014861957', '2097732320606507506', '2094457600259842065',
    '2069824386283319343', '2058975157503570132', '2014823103239749881', '2014257661035094246',
}


# 读取 HTML 中的数据区、锚点和普通链接，不需要安装浏览器或第三方模块。
class PageReader(HTMLParser):
    # 用空状态开始读取一个静态页面。
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.collect = False
        self.dataset = ''

    # 记录可访问目标，并识别嵌入时间索引的 JSON 标签。
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.links.append(attrs['href'])
        if tag == 'script' and attrs.get('id') == 'dataset':
            self.collect = True

    # 离开数据标签后不再读取后续脚本的内容。
    def handle_endtag(self, tag):
        if tag == 'script':
            self.collect = False

    # 只拼接指定 JSON 数据区的文本。
    def handle_data(self, data):
        if self.collect:
            self.dataset += data


# 用 X 帖子 ID 中的毫秒时间戳独立计算北京时间，与两个导出格式逐条对读。
def check_record(row, csv_row):
    post_id = row['id']
    instant = ((int(post_id) >> 22) + 1288834974657) / 1000
    created = datetime.fromtimestamp(instant, BEIJING).isoformat(timespec='seconds')
    assert START_DATE <= created[:10] and created <= CHECKED_AT, post_id
    assert created == row['date'] == csv_row['北京时间'], post_id
    assert row['url'] == csv_row['作者原帖'] == f'https://x.com/poteto/status/{post_id}', post_id
    assert row['summary'] and row['summary'] == csv_row['中文说明'], post_id
    assert '／'.join(row['topics']) == csv_row['主题'] and row['type'] == csv_row['形式'], post_id
    if row['parent']:
        assert re.fullmatch(r'https://x\.com/(?:\w+|i/web)/status/\d+', row['parent']), post_id


# 核对发布的主题页、索引顺序、原帖及本地导航，把断言与实际计数一起输出。
def main():
    page = PageReader()
    page.feed((BASE / 'index.html').read_text(encoding='utf-8'))
    rows = json.loads(page.dataset)
    with (BASE / '来源索引.csv').open(encoding='utf-8-sig', newline='') as stream:
        table = list(csv.DictReader(stream))

    # 两份独立文件应记录相同的唯一外层 ID，并且按发布时间倒序排列。
    ids = [r['id'] for r in rows]
    assert len(table) == len(rows) == len(set(ids)) > 0
    assert ids == sorted(ids, key=int, reverse=True)
    for row, csv_row in zip(rows, table):
        check_record(row, csv_row)

    # 视频专题记录的四个非 AI 反应片段是明确的排除样例，保留原帖供读者复核。
    guides = sorted(BASE.glob('[0-9][0-9]-*.md'))
    assert len(guides) == 5
    cited = set()
    for doc in guides:
        cited.update(re.findall(r'https://x\.com/poteto/status/(\d+)', doc.read_text(encoding='utf-8')))
    excluded = {'2107272652104864055', '2107283395831357610', '2109900862978138370', '2116416854193308052'}
    assert cited - set(ids) == excluded, sorted(cited - set(ids))
    for link in page.links:
        if link.startswith('#'):
            assert link[1:] in page.ids, link
        elif not link.startswith(('https://', 'http://')):
            assert (BASE / unquote(link)).is_file(), link

    # 汇报可以从这份交付物独立重算的计数。
    forms = Counter(r['type'] for r in rows)
    prompts = sum('提示词原句' in r['topics'] for r in rows)
    replies = sum(n for name, n in forms.items() if '回复' in name)
    # 确认初始长文仍在归档中，汇报实际累计数量。
    articles = {r['id'] for r in rows if r['type'] == 'X 长文'}
    assert ORIGINAL_ARTICLES <= articles, sorted(ORIGINAL_ARTICLES - articles)
    print(f'PASS · HTML 与 CSV 均为 {len(rows)} 条唯一、倒序、归档期内作者来源。')
    print(f'PASS · {len(articles)} 篇 X 长文，{prompts} 条有英文摘录的提示词，{replies} 条作者回复。')
    print(f'PASS · 5 份专题共引用 {len(cited)} 个作者原帖，其中 4 条是列明的排除样例。')
    print('PASS · 时间换算、原帖、上文格式和本地导航均通过。')


# 直接运行本文件，遇到不一致时以非零状态退出。
if __name__ == '__main__':
    main()
