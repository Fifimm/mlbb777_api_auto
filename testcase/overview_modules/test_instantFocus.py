#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto
@File    : test_instantFocus.py
@IDE     ：PyCharm
@Author  ：fyf
@Date    ：2025/7/23 下午9:05
"""
# from _curses import meta

# 文件路径：tests/test_instantFocus.py

import allure
import pytest
import pytest_check as check
from decimal import Decimal
from api.overview_modules.instantFocus_api import InstantFocusApi
from utils.db_connection_utils import DBUtil
from utils.yaml_util import ReadYamlFileUtil
from datetime import datetime
from data.instant_focus_fields import fields, field_names

@allure.epic("数据总览")
@allure.feature("今日焦点")
@allure.story("接口与数据库数据一致性校验")
@pytest.mark.parametrize("parent_channel_id, channel_id_list", [
    ("", []),
    # ("70", ["79"]),  # 举例：传入父渠道和子渠道
])
def test_instant_focus_data_matches_db(parent_channel_id, channel_id_list):
    date_today = datetime.today().strftime('%Y-%m-%d')  # 格式：2025-07-23

    with allure.step("Step 1: 调用接口获取今日焦点数据"):
        response = InstantFocusApi().get_instant_focus(parent_channel_id, channel_id_list)
        assert response.status_code == 200
        api_data = response.json()["data"]

    # SQL语句模板读取
    sql_map = ReadYamlFileUtil.read_yaml("../../data/sql/instant_focus_sql.yaml")

    # 渠道条件拼接
    if channel_id_list:
        channel_filter = f"AND channel_id IN ({','.join(channel_id_list)})"
    else:
        channel_filter = ""

    # 初始化数据库连接（只初始化一次）
    db_utils = {
        "main": DBUtil("main"),
        "backup": DBUtil("backup")
    }

    # SQL缓存，避免重复查询
    sql_cache = {}

    # 每个字段校验
    for field, meta in fields.items():
        cast_type = meta["type"]
        db_source = meta.get("db", "main")
        db_util = db_utils[db_source]

        sql_template = sql_map[field]
        sql = sql_template.format(date=date_today, channel_filter=channel_filter)

        db_value = list(db_util.fetch_one(sql).values())[0] or 0
        api_value = api_data.get(field, 0)

        # 类型转换
        if cast_type is Decimal:
            db_value = Decimal(str(db_value)).quantize(Decimal("0.01"))
            api_value = Decimal(str(api_value)).quantize(Decimal("0.01"))
        else:
            api_value = cast_type(api_value)

        field_cn = field_names.get(field, field)
        with allure.step(f"断言字段【{field_cn}】接口值: {api_value} == 数据库值: {db_value}"):
            check.equal(api_value, db_value, f"{field_cn} 接口返回: {api_value}，数据库返回: {db_value}")

        # assertion_message = f"{field_cn} 接口返回: {api_value}，数据库返回: {db_value}"
        #
        # with allure.step(f"断言字段【{field_cn}】"):
        #     if api_value != db_value:
        #         # 将断言失败的详细信息展示为红色高亮
        #         allure.attach(
        #             body=assertion_message,
        #             name=f"❌ 字段【{field_cn}】校验失败",
        #             attachment_type=allure.attachment_type.TEXT
        #         )
        #     check.equal(api_value, db_value, assertion_message)


# import allure
# import pytest
# import pytest_check as check
# from decimal import Decimal
# from api.overview_modules.instantFocus_api import InstantFocusApi
# from utils.db_connection_utils import DBUtil
# from utils.yaml_util import ReadYamlFileUtil
# from datetime import datetime
# from data.instant_focus_fields import fields, field_names
#
# @allure.epic("数据总览")
# @allure.feature("今日焦点")
# @allure.story("接口与数据库数据一致性校验")
# @pytest.mark.parametrize("parent_channel_id, channel_id_list", [
#     ("", []),
#     # ("100001", ["100002", "100003"]),  # 举例：传入父渠道和子渠道
# ])
# def test_instant_focus_data_matches_db(parent_channel_id, channel_id_list):
#     date_today = datetime.today().strftime('%Y-%m-%d')  # 格式：2025-07-23
#
#     with allure.step("Step 1: 调用接口获取今日焦点数据"):
#         response = InstantFocusApi().get_instant_focus(parent_channel_id, channel_id_list)
#         assert response.status_code == 200
#         api_data = response.json()["data"]
#
#     # SQL语句模板读取
#     sql_map = ReadYamlFileUtil.read_yaml("../../data/sql/instant_focus_sql.yaml")
#
#     # 渠道条件拼接
#     if channel_id_list:
#         channel_filter = f"AND channel_id IN ({','.join(channel_id_list)})"
#     else:
#         channel_filter = ""
#
#     # 每个字段校验
#     for field, cast_type in fields.items():
#         sql_template = sql_map[field]
#         sql = sql_template.format(date=date_today, channel_filter=channel_filter)
#         db_util = DBUtil()
#         db_value = list(db_util.fetch_one(sql).values())[0] or 0
#         # db_value = DBUtil.fetch_one(sql)[0] or 0
#         api_value = api_data.get(field, 0)
#
#         # 类型转换
#         if cast_type is Decimal:
#             db_value = Decimal(str(db_value)).quantize(Decimal("0.01"))
#             api_value = Decimal(str(api_value)).quantize(Decimal("0.01"))
#         else:
#             api_value = cast_type(api_value)
#
#         field_cn = field_names.get(field, field)
#         # with allure.step(f"断言字段【{field_cn}】接口值: {api_value} == 数据库值: {db_value}"):
#         #     check.equal(api_value, db_value, f"{field_cn} 接口返回: {api_value}，数据库返回: {db_value}")
#
#         assertion_message = f"{field_cn} 接口返回: {api_value}，数据库返回: {db_value}"
#
#         with allure.step(f"断言字段【{field_cn}】"):
#             if api_value != db_value:
#                 # 将断言失败的详细信息展示为红色高亮
#                 allure.attach(
#                     body=assertion_message,
#                     name=f"❌ 字段【{field_cn}】校验失败",
#                     attachment_type=allure.attachment_type.TEXT
#                 )
#             check.equal(api_value, db_value, assertion_message)
#
