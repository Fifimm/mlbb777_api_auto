# -*- coding: utf-8 -*-
from decimal import Decimal

# 字段映射，显示为中文
field_names = {
    'newMember': '今日新增',
    'firstRechargePeople': '今日首充',
    'newAgent': '今日代理',
    'memberTotal': '会员总数',
    'firstRechargeTotal': '首充总数',
    'agentTotal': '代理总数',
    'rechargeAmount': '充值金额',
    'rechargePeople': '充值人数',
    # 'rechargeCount': '充值次数',
    'withdrawAmount': '提现金额',
    'withdrawPeople': '提现人数',
    'bountyGameTotalInvestment': '今日约战有效投注',
    'bountyGameBetCount': '今日注单',
    'bountyGameBetPeople': '约战人数',
    'commissionToday': '今日佣金',
    'commissionExtractableToday': '今日可提现佣金',
    # 'totalMemberBalance': '总会员余额',
    # 'totalGBBalance': '总GB',
}

# 字段类型映射
fields = {
    'newMember': {"type": int, "db": "backup"},
    'firstRechargePeople': {"type": int, "db": "main"},
    'newAgent': {"type": int, "db": "backup"},
    'memberTotal': {"type": int, "db": "backup"},
    'firstRechargeTotal': {"type": int, "db": "backup"},
    'agentTotal': {"type": int, "db": "backup"},
    'rechargeAmount': {"type": Decimal, "db": "main"},
    'rechargePeople': {"type": int, "db": "main"},
    # 'rechargeCount': {"type": int, "db": "main"}
    'withdrawAmount': {"type": Decimal, "db": "main"},
    'withdrawPeople': {"type": int, "db": "main"},
    'bountyGameTotalInvestment': {"type": Decimal, "db": "main"},
    'bountyGameBetCount': {"type": int, "db": "main"},
    'bountyGameBetPeople': {"type": int, "db": "main"},
    'commissionToday': {"type": Decimal, "db": "backup"},
    'commissionExtractableToday': {"type": Decimal, "db": "backup"},
    # 'totalMemberBalance': {"type": Decimal, "db": "backup"},
    # 'totalGBBalance': {"type": Decimal, "db": "backup"},
}

# fields = {
#     'rechargeAmount': Decimal,
#     'rechargePeople': int,
#     'firstRechargePeople': int,
#     'firstRechargeTotal': Decimal,
#     'rechargeCount': int,
#     # 可继续添加
# }
