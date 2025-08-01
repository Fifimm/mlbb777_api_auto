#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：test.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:22 
"""
# import base64
# import hmac
# import hashlib
# import time
# import struct

# from utils.SendMessageUtil import SendMessageUtil

# def get_hotp_token(secret, intervals_no):
#     """生成HOTP令牌"""
#     key = base64.b32decode(secret, True)
#     msg = struct.pack(">Q", intervals_no)
#     h = hmac.new(key, msg, hashlib.sha1).digest()
#     o = h[19] & 15
#     h = (struct.unpack(">I", h[o:o+4])[0] & 0x7fffffff) % 1000000
#     return h
#
# def get_totp_token(secret):
#     """生成TOTP令牌"""
#     # 30秒的时间窗口
#     intervals_no = int(time.time()) // 30
#     return get_hotp_token(secret, intervals_no)
#
# # 你的密钥
# secret_key = "IWJCEXO4C6WNHOGIQIUWNBPB3NGQEW4C"
#
# # 生成当前验证码
# current_code = get_totp_token(secret_key)
# print(f"当前验证码: {current_code:06d}")


# webhook = "https://oapi.dingtalk.com/robot/send?access_token=b6ec810e87cad47c8ecc487857e00828dd22459c04757caec640d04863c35229"
# secret = "SEC0d7ea18f9c35455ebc9c5d4e554255e64502ba18e1ae7880dbbed3e035e7c731"
#
# signed_url = SendMessageUtil.get_signed_url(webhook, secret)
#
# SendMessageUtil.send_ding_talk_results_msg(
#     webhook=signed_url,
#     desc="接口自动化测试报告",
#     cases_total=100,
#     cases_success_total=90,
#     cases_fail_total=5,
#     cases_error_total=3,
#     cases_skipped_total=2,
#     cases_time_total=42.7,
#     failed_cases_list=["test_login", "test_register"],
#     cases_report_address="http://example.com/report.html"
# )
#
# SendMessageUtil.send_ding_talk_notifying_officer(signed_url, notifying_officer=["@all"])


# if __name__ == '__main__':
#     webhook = "https://oapi.dingtalk.com/robot/send?access_token=b6ec810e87cad47c8ecc487857e00828dd22459c04757caec640d04863c35229"
#     secret = "SEC0d7ea18f9c35455ebc9c5d4e554255e64502ba18e1ae7880dbbed3e035e7c731"
#     cases_report_address = "http://example.com/report.html"
#     desc = "日常构建 · 接口自动化测试"
#
#     SendMessageUtil.send_allure_report_to_group(
#         webhook=webhook,
#         secret=secret,
#         cases_report_address=cases_report_address,
#         desc=desc,
#         total=100,
#         passed=95,
#         failed=3,
#         error=1,
#         skipped=1,
#         duration=62.88,
#         failed_cases=["test_login_fail", "test_invalid_token", "test_update_user_info"]
#     )


# a= 1
# b= 1
# c = a *b
#
# def num_sum(a,b):
#     return a+b
# c = num_sum(a,b)
#
# class math:
#     def num_sum(self, a, b):
#         return a + b

# 测试登录功能
# if __name__ == "__main__":
#     # 示例：调用登录接口进行测试
#     login_api = LoginApi()
#     response = login_api.login_modules('admin333', '@java1808')
#
#     # 打印响应结果
#     print(response.json())
