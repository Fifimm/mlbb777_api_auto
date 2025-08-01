#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：login_api.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:19 
"""
import requests
import logging
from config.config import SYSTEM_URL, LOGIN_SECRET_KEY
from utils.context_global_data import ContextGlobalData
from utils.google_otp_util import GoogleOtpUtil


class LoginApi:
    def __init__(self):
        # 登录接口完整地址
        self.url = SYSTEM_URL + "/admincenter-api/login"

    def login(self, userName, password):
        """
        登录接口调用
        ✅ 发送 POST 请求进行登录
        ✅ 自动生成动态验证码（如启用 Google OTP）
        ✅ 登录成功后提取 access_token 存入上下文变量（ContextGlobalData）

        参数：
            userName (str): 登录用户名
            password (str): 登录密码

        返回：
            response (requests.Response): 登录接口完整响应对象（含请求体）

        异常：
            - 若 code ≠ 0，记录错误日志并抛出异常
            - 若接口调用或解析异常，将记录堆栈日志并抛出
        """
        # 构造请求体，包含动态验证码
        data = {
            "userName": userName,
            "password": password,
            "code": GoogleOtpUtil.get_totp_token(LOGIN_SECRET_KEY)  # 生成 Google 动态验证码
        }

        try:
            # 发起 POST 请求
            response = requests.post(self.url, json=data)
            json_data = response.json()

            # 登录失败：记录日志并抛异常
            if json_data.get("code") != 0:
                logging.error(f"[登录失败] 请求参数: {data}, 响应: {json_data}")
                raise Exception("登录失败，请检查用户名、密码或验证码")

            # 登录成功：提取并保存 token 到上下文
            token = json_data["data"]["accessToken"]
            ContextGlobalData.set("access_token", token)
            print(f"[登录成功] 设置的 token 为: {token}")

            return response

        except Exception:
            logging.exception("[登录异常] 接口请求或响应解析异常")
            raise
