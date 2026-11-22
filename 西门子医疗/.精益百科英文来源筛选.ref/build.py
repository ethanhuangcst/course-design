from pathlib import Path
from collections import Counter
import sys
try:
    import openpyxl
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--quiet', 'openpyxl>=3.1.0'])
    import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
TITLE = '精益百科英文来源筛选'
OUT = ROOT.parent / (TITLE + '.xlsx')
TOPICS = dict(zip('ABCDEFG', ['精益基础','价值流与指标','流动与拉动','标准化作业与设备','现场质量','日常管理','医疗与服务改进']))
STATUS = {'R':'仅作参考','U':'许可未核，仅作参考','B':'有条件复用：CC BY 4.0','N':'有条件复用：CC BY-NC 4.0','D':'有条件复用：馆藏定制条款','X':'有条件复用：CC BY-NC-ND 4.0','S':'有条件复用：CC BY-NC-SA 4.0','G':'机构条款或混合权利待核，仅作参考','H':'版本或法域待核，仅作参考'}

def xl_color(v):
    return 'FF' + v.removeprefix('#').upper()
XL_NAVY=xl_color('#28466B')
XL_WHITE=xl_color('#FFFFFF')
XL_LIGHT=xl_color('#F1F5FA')
XL_WARNING=xl_color('#FFF0D9')
XL_LINK=xl_color('#205C90')
XL_TEXT=xl_color('#24344A')

book = openpyxl.Workbook()
book.remove(book.active)
book.properties.title = TITLE

def sheet(name, head, widths, rows, links=(), status=None):
    ws = book.create_sheet(name)
    ws.append(head)
    for row in rows:
        assert len(row) == len(head), row
        ws.append(row)
    for i,w in enumerate(widths,1):
        ws.column_dimensions[get_column_letter(i)].width=w
    ws.row_dimensions[1].height=27
    for cells in ws.iter_rows(min_row=1, max_row=len(rows)+1):
        for cell in cells:
            if cell.row==1:
                cell.fill=PatternFill('solid',fgColor=XL_NAVY)
                cell.font=Font(name='Arial',bold=True,color=XL_WHITE,size=11)
            else:
                cell.font=Font(name='Arial',color=XL_TEXT,size=11)
                if cell.row%2==0:
                    cell.fill=PatternFill('solid',fgColor=XL_LIGHT)
                if cell.column in links and isinstance(cell.value,str) and cell.value.startswith('https://'):
                    cell.hyperlink=cell.value
                    cell.font=Font(name='Arial',underline='single',color=XL_LINK,size=10)
            cell.alignment=Alignment(vertical='center' if cell.row==1 else 'top',wrap_text=True)
    ws.freeze_panes='D2' if name=='正文清单' else 'A2'
    if len(rows)>4:
        ws.auto_filter.ref=f'A1:{get_column_letter(len(head))}{len(rows)+1}'
    if status:
        col=get_column_letter(status)
        ws.conditional_formatting.add(f'{col}2:{col}{len(rows)+1}',FormulaRule(formula=[f'OR(ISNUMBER(SEARCH("待核",{col}2)),ISNUMBER(SEARCH("未核",{col}2)))'],fill=PatternFill('solid',fgColor=XL_WARNING)))
    ws.sheet_view.showGridLines=False
    ws.sheet_view.zoomScale=90
    return ws

def matrix(name):
    return [tuple(line.split('|')) for line in (ROOT / name).read_text().splitlines() if line.strip()]
seeds=matrix('seed-audit.txt')
checks=matrix('checks.txt')
gaps=matrix('gaps.txt')
refs=[]
for file in sorted(ROOT.glob('*.data')):
    for line in file.read_text().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        a, tag, title, url, pos, question, license, note=line.split('|')
        refs.append((a, tag, title, url, pos, question, STATUS[license], note))
assert len({r[3].removesuffix('/') for r in refs})==len(refs), 'duplicate URL'
assert len({r[2].lower() for r in refs})==len(refs), 'duplicate title'
refs.sort(key=lambda r:(r[0],r[1]!='种子'))
body=[(f'R{i:02}',TOPICS[a],tag,title,url,pos,question,license,note) for i,(a,tag,title,url,pos,question,license,note) in enumerate(refs,1)]
counts=Counter(r[1] for r in body)
rights=Counter(r[7].startswith('有条件') for r in body)
notes = [(f'正文清单：{len(body)} 条', '同一著作的 DOI、出版社页面和馆藏副本不重复计数；同一手册不按章节拆开计数。独立发布、有各自正文的术语词条分别计数。'),('核验日期：2026-11-21','正文计数要求可打开英文实质内容并定位证据。公开阅读不等于有权上传原文。'), ('可直接复用：0 条','公有领域必须明确适用于目标法域及所列版本，或正文明确 CC0。部署法域未确认，按中国大陆使用场景保守标注。本轮没有确认可直接复用的正文。'), (f'有条件复用：{rights[True]} 条','CC BY 须保留署名、许可链接并标注改动。CC BY-NC 还限制商业使用。含 ND 的许可不得分发改编版本，包括翻译。另查第三方图表和附件。'), (f'仅作参考：{rights[False]} 条','包括已知保留版权、授权未核、机构条款或法域待核。只留链接和原创核验说明，不把许可未核算作已获授权。'), ('已知网站条款','美国国家标准与技术研究院区分美国联邦作品、境外许可及第三方作品；精益企业研究所保留网站版权；另查 IHI 模型图和 MIT OCW 使用条款。不从期刊品牌推断单篇文章许可。'),('有条件不等于可上传','CC BY-NC-SA 的改编分发还涉及相同方式共享；馆藏定制条款与 CC 不同。入库前应按实际用途检查站点条款、复制与储存范围、翻译、检索展示及第三方内容。'),(f'种子正文：{sum(r[2]=="种子" for r in body)} 条','其余种子只提供书目或预览，不计入正文；能支持同一主题的独立文章不视为经典著作的全文。'),('中文题检查范围','按来源正文定位做案头核对，不是知识库检索实测；未写入知识库，未复制第三方原文、图表或模板。')]+[(k,f'{counts[k]} 条') for k in TOPICS.values()]
ws=sheet('正文清单',['编号','主题','来源批次','英文来源','正文链接','证据位置','能回答的问题','复用状态','来源类型、许可或结论边界'],[9,19,12,47,42,36,39,30,52],body,(5,),8)
sheet('种子核对',['种子','原始链接','核验结论','补证链接','说明'],[42,43,24,43,69],seeds,(2,4),3)
sheet('中文问题检查',['问题类型','代表性中文问题','检查结论','可核验回答或判断','证据定位'],[16,48,22,78,53],checks)
sheet('证据缺口',['未解决问题','缺口在哪里','下一轮应查什么','已有线索'],[49,56,66,43],gaps,(4,))
sheet('计数与复用口径',['项目','说明'],[33,103],notes)
book.active=0
assert len(seeds)==15
assert len(TOPICS)==len(counts)
assert rights[True]+rights[False]==len(body)
assert not OUT.exists() or '--rebuild' in sys.argv
book.save(OUT)
reopened=openpyxl.load_workbook(OUT)
assert reopened['正文清单'].max_row==len(body)+1
assert all(r[4].hyperlink for r in list(reopened['正文清单'].rows)[1:])
print(len(body), counts, rights, OUT)
