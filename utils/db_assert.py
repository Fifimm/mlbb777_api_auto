#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：db_assert.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:55 
"""
import logging
import allure

from utils.db_connection_utils import DBUtil


class DBAssert:
    """
    数据库断言工具类，封装常用断言方法，集成Allure步骤和日志。
    """

    def __init__(self):
        self.db = DBUtil()

    @allure.step("断言数据库记录存在：{sql}")
    def assert_record_exists(self, sql: str) -> None:
        """
        断言查询结果存在记录

        :param sql: 查询SQL语句
        """
        result = self.db.fetch_one(sql)
        allure.attach(
            body=f"SQL 查询语句：{sql}\n\n查询结果：{result}",
            name="数据库记录存在断言",
            attachment_type=allure.attachment_type.TEXT
        )
        assert result is not None, f"❌ 数据库记录不存在，SQL: {sql}"
        logging.info(f"✅ 记录存在断言通过，查询结果：{result}")

    @allure.step("断言数据库记录不存在：{sql}")
    def assert_record_not_exists(self, sql: str) -> None:
        """
        断言查询结果无记录

        :param sql: 查询SQL语句
        """
        result = self.db.fetch_one(sql)
        allure.attach(
            body=f"SQL 查询语句：{sql}\n\n查询结果：{result}",
            name="数据库记录不存在断言",
            attachment_type=allure.attachment_type.TEXT
        )
        assert result is None, f"❌ 数据库记录仍然存在，SQL: {sql}"
        logging.info("✅ 记录不存在断言通过")

    def assert_field_value(self, sql: str, field: str, expected_value) -> None:
        """
        断言查询结果中某字段的值匹配预期

        :param sql: 查询SQL语句
        :param field: 断言字段名
        :param expected_value: 期望值
        """
        result = self.db.fetch_one(sql)
        assert result is not None, f"❌ 没有查到记录，SQL: {sql}"

        if field not in result:
            raise AssertionError(f"❌ 字段 {field} 不存在于查询结果中。结果字段：{list(result.keys())}")

        actual = result.get(field)

        # 类型兼容处理，避免字符串与数字直接比较失败
        if isinstance(actual, (int, float)) and isinstance(expected_value, str):
            try:
                expected_value = type(actual)(expected_value)
            except Exception:
                pass

        assert actual == expected_value, (
            f"❌ 字段 {field} 不匹配，期望：{expected_value}（类型：{type(expected_value).__name__}），"
            f"实际：{actual}（类型：{type(actual).__name__}）"
        )

        logging.info(f"✅ 字段 {field} 断言成功：{actual} == {expected_value}")

    def assert_fields_match(self, sql: str, expected_dict: dict) -> None:
        """
        断言查询结果多字段匹配预期值

        :param sql: 查询SQL语句
        :param expected_dict: 字段名与期望值字典
        """
        result = self.db.fetch_one(sql)
        assert result is not None, f"❌ 没有查到记录，SQL: {sql}"

        for field, expected in expected_dict.items():
            actual = result.get(field)

            # 类型兼容处理
            if isinstance(actual, (int, float)) and isinstance(expected, str):
                try:
                    expected = type(actual)(expected)
                except Exception:
                    pass

            assert actual == expected, f"❌ 字段 {field} 不匹配，期望：{expected}，实际：{actual}"
            logging.info(f"✅ 字段 {field} 匹配成功：{actual}")

        logging.info("✅ 所有字段断言通过")

    def close(self) -> None:
        """关闭数据库连接"""
        self.db.close()
