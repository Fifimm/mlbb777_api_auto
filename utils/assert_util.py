#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：assert_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:27 
"""
import logging
import allure
from requests import Response
from typing import Any


class AssertUtil:
    """
    响应断言工具类，封装常用接口响应断言方法，集成Allure步骤和日志记录。
    """

    @staticmethod
    @allure.step("断言响应状态码为 {expected_code}")
    def assert_status_code(response: Response, expected_code: int = 200) -> None:
        """
        断言响应状态码

        :param response: requests.Response 对象
        :param expected_code: 期望的状态码，默认200
        """
        actual = response.status_code
        logging.info(f"断言状态码：实际={actual}，期望={expected_code}")
        assert actual == expected_code, f"❌ 状态码断言失败：实际={actual}，期望={expected_code}"

    @staticmethod
    @allure.step("断言响应JSON中字段 {key} 的值为 {expected_value}")
    def assert_json_key_value(response: Response, key: str, expected_value: Any) -> Any:
        """
        断言响应JSON中指定字段的值

        :param response: requests.Response 对象
        :param key: 断言字段名
        :param expected_value: 期望值
        :return: 实际字段值
        """
        try:
            json_data = response.json()
        except Exception as e:
            logging.error(f"响应体不是有效JSON，无法断言字段值：{e}")
            raise AssertionError("响应体不是有效JSON，无法断言字段值")

        actual = json_data.get(key)
        logging.info(f"断言字段[{key}]：实际={actual}，期望={expected_value}")
        assert actual == expected_value, (
            f"❌ 字段值断言失败：字段={key}，实际={actual}，期望={expected_value}"
        )
        return actual

    @staticmethod
    @allure.step("断言响应JSON中包含字段 {key}")
    def assert_json_has_key(response: Response, key: str) -> None:
        """
        断言响应JSON包含指定字段

        :param response: requests.Response 对象
        :param key: 字段名
        """
        try:
            json_data = response.json()
        except Exception as e:
            logging.error(f"响应体不是有效JSON，无法断言字段存在：{e}")
            raise AssertionError("响应体不是有效JSON，无法断言字段存在")

        logging.info(f"断言字段存在：{key} in {json_data}")
        assert key in json_data, f"❌ JSON中不包含字段：{key}"

    @staticmethod
    @allure.step("断言响应内容包含字符串：{expected_substring}")
    def assert_response_contains(response: Response, expected_substring: str) -> None:
        """
        断言响应内容包含指定字符串

        :param response: requests.Response 对象
        :param expected_substring: 期望包含的字符串
        """
        actual_text = response.text
        logging.info(f"断言响应包含字符串：'{expected_substring}'")
        assert expected_substring in actual_text, f"❌ 响应中未包含字符串：'{expected_substring}'"
