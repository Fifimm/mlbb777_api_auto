#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：test_login.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:46 
"""
import allure
import pytest

from utils.assert_util import AssertUtil
from utils.api_logger_util import ApiLoggerUtil
from utils.allure_log_util import AllureLogUtil
from api.login_modules.login_api import LoginApi


@allure.epic("登录管理")
@allure.feature("登录模块")
@allure.description("验证登录功能：使用正确的用户名和密码进行登录")
@allure.testcase('http://43.198.135.31:8000/bug-browse-2.html#app=qa', name='缺陷链接')
@pytest.mark.login
class TestLogin:
    """
    登录功能测试类
    用于验证登录接口在输入正确的用户名和密码时是否能正常返回。
    """

    @allure.title("登录成功 - 正确用户名和密码")
    @allure.step("步骤：调用登录接口并断言响应")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.run(order=1)
    def test_login_success(self):
        """
        用例描述：
        验证使用正确的用户名和密码登录系统是否成功，断言状态码和业务响应码。
        """

        # ===== Step 1: 发送登录请求 =====
        response = LoginApi().login("admin333", "@java1808")

        # ===== Step 2: Allure 附加请求和响应内容 =====
        AllureLogUtil.attach_request_response(response.request, response)

        # ===== Step 3: 企业级日志记录（包含请求+响应+耗时+告警）=====
        ApiLoggerUtil.logger(response)

        # ===== Step 4: 状态码断言 =====
        AssertUtil.assert_status_code(response, 200)

        # ===== Step 5: 业务码断言 =====
        AssertUtil.assert_json_key_value(response, "code", 0)

