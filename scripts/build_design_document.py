# -*- coding: utf-8 -*-
"""从最终 SQL 生成20表数据字典与可编辑 Mermaid 图；负责人王乐之（2411302），AI辅助开发。"""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
sql=(root/'data/install.sql').read_text(encoding='utf-8')
tables=[]
for match in re.finditer(r'CREATE TABLE `([^`]+)` \((.*?)\n\) ENGINE=',sql,re.S):
    name,body=match.groups()
    columns=[]
    for line in body.splitlines():
        m=re.match(r'\s*`([^`]+)`\s+(.+?)(?:,)?$',line)
        if m:
            field,decl=m.groups();comment=re.search(r"COMMENT '([^']*)'",decl)
            columns.append((field,decl.split(' COLLATE')[0].split(' COMMENT')[0].rstrip(','),comment[1] if comment else ''))
    indexes=re.findall(r'(?:UNIQUE KEY|KEY) `([^`]+)` \(([^)]+)\)',body)
    foreign=re.findall(r'FOREIGN KEY \(`([^`]+)`\) REFERENCES `([^`]+)` \(`([^`]+)`\)',body)
    tables.append((name,columns,indexes,foreign))
assert len(tables)==20,len(tables)
fig=root/'figures';fig.mkdir(exist_ok=True)
def relationship(parent,child,field):
    body=re.search(r'CREATE TABLE `'+re.escape(child)+r'` \((.*?)\n\) ENGINE=',sql,re.S)[1]
    declaration=re.search(r'`'+re.escape(field)+r'` ([^\n]+)',body)[1]
    left='||' if 'NOT NULL' in declaration else '|o'
    right='o|' if re.search(r'UNIQUE KEY `[^`]+` \(`'+re.escape(field)+r'`\)',body) else 'o{'
    return left+'--'+right
er=['erDiagram']
for name,columns,indexes,foreign in tables:
    er.append('    '+name+' {')
    for field,decl,_ in columns:
        typ=re.match(r'\w+',decl)[0]
        er.append(f'        {typ} {field}'+(' PK' if field=='id' else ''))
    er.append('    }')
    for field,target,targetfield in foreign:er.append(f'    {target} {relationship(target,name,field)} {name} : "{field}"')
(fig/'绿茵数据团队_20表ER图(2413581_2411302).mmd').write_text('\n'.join(er)+'\n',encoding='utf-8')
public={'wc_sys_user','wc_sys_team','wc_sys_member','wc_content_announcement','wc_sys_assignment','wc_sys_audit','wc_sys_notification','wc_fan_post','wc_fan_comment'}
for filename,selected in [('37_public_er',public),('38_worldcup_er',{x[0] for x in tables}-public)]:
    edges=[(target,name,field) for name,columns,indexes,foreign in tables if name in selected for field,target,key in foreign]
    nodes=selected|{x[0] for x in edges};alias={x:x.removeprefix('wc_') for x in nodes}
    diagram=['erDiagram']
    for name in sorted(nodes):diagram.extend(['    '+alias[name]+' {','        bigint id PK','    }'])
    for parent,child,field in edges:diagram.append(f'    {alias[parent]} {relationship(parent,child,field)} {alias[child]} : "{field}"')
    (fig/(filename+'.mmd')).write_text('\n'.join(diagram)+'\n',encoding='utf-8')
modules='''flowchart LR
  V[访客] --> Q[赛事查询]
  V --> C[球迷社区]
  U[登录成员] --> F[球队与比赛收藏]
  U --> C
  U --> N[赛事关注通知]
  N --> DB
  A[管理员] --> M[赛事后台维护]
  A --> I[数据导入]
  A --> R[审核公告与日志]
  Q --> S[积分与射手统计]
  Q --> D[四类动态图表]
  I --> DB[(MySQL 20表)]
  M --> DB
  F --> DB
  C --> DB
  S --> DB
  D --> DB
'''
flow='''flowchart TD
  A[原始文本与公开球员名单] --> B[来源摘要和许可记录]
  B --> C[解析64场及事件]
  C --> D{数量、引用、比分校验}
  D -- 失败 --> E[预览错误并停止]
  D -- 通过 --> F[管理员确认POST]
  F --> G[MySQL事务]
  G --> H[按自然键更新届次、球队、球员、比赛、事件]
  H --> I{外键或唯一键错误}
  I -- 是 --> J[回滚并反馈]
  I -- 否 --> K[提交]
  K --> L[查询、积分与动态可视化]
'''
(fig/'绿茵数据团队_系统模块图(2413581_2411302).mmd').write_text(modules,encoding='utf-8')
(fig/'绿茵数据团队_数据导入流程图(2413581_2411302).mmd').write_text(flow,encoding='utf-8')
doc=['# 绿茵数据团队_数据库与赛事模块设计(2413581_2411302)','','负责人：王乐之（2411302）；AI辅助整理。结构依据 `data/install.sql`，图源文件见 `figures/*.mmd`。','','## 设计概要','','MySQL 8、InnoDB、utf8mb4；20张业务表，统一 `id` 主键。公共账户/社区9表由黄奕浩负责，赛事/收藏11表由王乐之负责。前台采用 Yii2 Advanced MVC；公共身份和管理员基类保持原实现。','','## 20表数据字典']
for name,columns,indexes,foreign in tables:
    doc.extend(['',f'### {name}','','|字段|SQL定义|说明|','|---|---|---|'])
    for field,decl,comment in columns:doc.append(f'|`{field}`|`{decl}`|{comment}|')
    doc.extend(['', '索引：'+('；'.join(f'`{key}` ({fields})' for key,fields in indexes) or '仅主键')+'。'])
    doc.append('外键：'+('；'.join(f'`{field}` → `{target}.{key}`' for field,target,key in foreign) or '无')+'。')
doc.extend(['','## 统计口径','','- 小组积分按常规时间比分计：胜3、平1、负0；依次比较总积分、净胜球、进球数、相互比赛积分、相互净胜球、相互进球数和纪律分；完全并列显示抽签状态。','- 同一球员同一场黄牌扣1分、两黄变红扣3分、直接红牌扣4分、黄牌后直接红牌扣5分，按一种类别计分。','- 射手榜统计goal和penalty_goal，排除乌龙球和点球大战；四类动态图表按筛选从MySQL聚合。','','## 赛事关注通知','','- 收藏比赛发送当前赛况；后台编辑和导入提交后的赛程、状态与比分变化通知比赛及两队收藏者。','- 接收人按用户合并；dedup_key由比赛、用户和状态摘要组成，唯一索引防止重复通知。','- 我的收藏展示本人最近十条通知，后台显示接收人、邮件渠道和状态。','','## 数据来源与许可','','- 原始赛果与事件：OpenFootball 2022，CC0-1.0。','- 球员阵容：stiles/world-cup 2022 players.csv；来源URL和摘要见data/raw/sources.json。','- 四场开赛时间按FIFA Training Centre逐场报告核对，记录见data/raw/verified_kickoff_times.json；Asia/Qatar转换UTC后入库。','- 纪律分规则：https://www.fifa.com/en/articles/ten-queries-about-qatar-2022-world-cup/ 。','','## Gii与设计文件','','已执行Yii Gii CLI，生成11个Model与FootballMatch CRUD基线；生成文件在docs/gii-generated，页面截图在figures/33_gii.png。正式设计TeX/PDF位于data/team。',''])
(root/'docs/绿茵数据团队_数据库与赛事模块设计(2413581_2411302).md').write_text('\n'.join(doc),encoding='utf-8')
print('tables',len(tables),'columns',sum(len(x[1]) for x in tables))
