#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto
@File    ：test_membership_level.py
@IDE     ：PyCharm
@Author  ：HeWeiHua
@Date    ：2025/6/7 下午9:05
"""
import allure
import pytest
import json

from utils.assert_util import AssertUtil
from utils.allure_log_util import AllureLogUtil
from utils.api_logger_util import ApiLoggerUtil
from api.member_modules.membership_level_api import MemberApi


@allure.epic("会员管理")
@allure.feature("自动层级、特殊层级")
@allure.description("验证自动会员层级功能：新增、编辑、查询、删除接口流程")
@allure.testcase(
    url='http://43.198.135.31:8000/bug-browse-2.html#app=qa',
    name='缺陷链接'
)
class TestMembershipLevel:
    '''设置层级名称'''
    tier_name = "121"

    def _get_level_id(self):
        '''获取会员层级id'''
        return MemberApi().getId(1,100, self.tier_name)

    @allure.title("创建自动会员层级成功")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.run(order=2)
    def test_create_auto_level_success(self):
        """测试新增自动会员层级接口是否成功"""

        with allure.step("步骤 1：调用创建自动会员层级接口"):
            response = MemberApi().create_auto_level(self.tier_name, 1, "最强王者")

        with allure.step("步骤 2：附加请求与响应内容"):
            AllureLogUtil.attach_request_response(response.request, response)

        with allure.step("步骤 3：记录企业级日志"):
            ApiLoggerUtil.logger(response)

        with allure.step("步骤 4：断言状态码和业务码"):
            AssertUtil.assert_status_code(response, 200)
            AssertUtil.assert_json_key_value(response, "code", 0)

    @allure.title("编辑自动会员层级成功")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_update_auto_level_success(self):
        """测试编辑自动会员层级接口是否成功"""
        tier_id = self._get_level_id()

        with allure.step("步骤 1：调用编辑自动会员层级接口"):
            response = MemberApi().update_auto_level(tier_id, self.tier_name, 2, "最强王者")

        with allure.step("步骤 2：附加请求与响应内容"):
            AllureLogUtil.attach_request_response(response.request, response)

        with allure.step("步骤 3：记录企业级日志"):
            ApiLoggerUtil.logger(response)

        with allure.step("步骤 4：断言状态码和业务码"):
            AssertUtil.assert_status_code(response, 200)
            AssertUtil.assert_json_key_value(response, "code", 0)

    @allure.title("删除自动会员层级成功")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_delete_auto_level_success(self):
        """测试删除自动会员层级接口是否成功"""
        tier_ids = self._get_level_id()
        with allure.step("步骤 1：调用删除自动会员层级接口"):
            response = MemberApi().delete_auto_level([tier_ids])

        with allure.step("步骤 2：附加请求与响应内容"):
            AllureLogUtil.attach_request_response(response.request, response)

        with allure.step("步骤 3：记录企业级日志"):
            ApiLoggerUtil.logger(response)

        with allure.step("步骤 4：断言状态码和业务码"):
            AssertUtil.assert_status_code(response, 200)
            AssertUtil.assert_json_key_value(response, "code", 0)

    @allure.title("获取自动会员层级列表成功")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_search_auto_level_success(self):
        """测试获取自动会员层级列表接口是否成功"""

        with allure.step("步骤 1：调用获取自动会员层级列表接口"):
            response = MemberApi().search_auto_level(1,100)
            # print(response.text)

        with allure.step("步骤 2：附加请求与响应内容"):
            AllureLogUtil.attach_request_response(response.request, response)

        with allure.step("步骤 3：记录企业级日志"):
            ApiLoggerUtil.logger(response)

        with allure.step("步骤 4：断言状态码和业务码"):
            AssertUtil.assert_status_code(response, 200)
            AssertUtil.assert_json_key_value(response, "code", 0)

