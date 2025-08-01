#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：notification_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午11:17 
"""
import logging
import time
import hmac
import base64
import hashlib
import urllib.parse
import requests
from typing import List, Optional, Union

# 设置日志输出格式
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')


class SendMessageUtil:

    @staticmethod
    def send_ding_talk_text_msg(webhook: str, content: str) -> None:
        """
        向钉钉发送纯文本消息。
        """
        body = {
            "msgtype": "text",
            "text": {"content": content}
        }

        try:
            response = requests.post(url=webhook, json=body)
            response.raise_for_status()
            logging.info(f"钉钉文本消息发送成功: {response.json()}")
        except requests.RequestException as e:
            logging.error(f"钉钉文本消息发送失败: {e}")
    @staticmethod
    def send_feishu_results_msg(
        webhook: str,
        desc: str,
        cases_total: int,
        cases_success_total: int,
        cases_fail_total: int,
        cases_error_total: int,
        cases_skipped_total: int,
        cases_time_total: float,
        failed_cases_list: Optional[List[str]],
        cases_report_address: str
    ) -> None:
        """
        向飞书发送自动化测试结果的卡片消息。
        """
        # 构建消息内容结构
        elements = [
            {"tag": "div", "text": {"tag": "lark_md", "content": f"**📋 {desc}**"}},
            {"tag": "hr"},
            {"tag": "div", "text": {"tag": "lark_md", "content": (
                f"🔢 **用例总数**：{cases_total}\n"
                f"✅ **成功用例数**：{cases_success_total}\n"
                f"💥 **失败用例数**：{cases_fail_total}\n"
                f"❌ **错误用例数**：{cases_error_total}\n"
                f"⏭️ **跳过用例数**：{cases_skipped_total}\n"
                f"⏱️ **运行耗时**：{cases_time_total} 秒"
            )}}
        ]

        # 如果有失败用例，追加展示
        if failed_cases_list and failed_cases_list != ["无"]:
            failed_cases_md = "\n".join([f"- {case}" for case in failed_cases_list])
            elements.append({
                "tag": "div",
                "text": {"tag": "lark_md", "content": f"**❗失败用例列表：**\n{failed_cases_md}"}
            })

        # 添加查看报告的按钮
        elements.append({
            "tag": "action",
            "actions": [{
                "tag": "button",
                "text": {"tag": "plain_text", "content": "📄 查看测试报告"},
                "type": "primary",
                "url": cases_report_address
            }]
        })

        # 构建最终 payload
        card_payload = {
            "msg_type": "interactive",
            "card": {
                "config": {"wide_screen_mode": True},
                "header": {
                    "title": {"tag": "plain_text", "content": "自动化测试结果"}
                },
                "elements": elements
            }
        }

        # 发送请求
        try:
            response = requests.post(url=webhook, json=card_payload)
            response.raise_for_status()
            logging.info(f"飞书测试结果卡片消息发送成功: {response.json()}")
        except requests.RequestException as e:
            logging.error(f"飞书测试结果卡片消息发送失败: {e}")

    @staticmethod
    def send_feishu_notifying_officer(webhook: str, notifying_officer: Union[List[str], str] = ["@all"]) -> None:
        """
        向飞书发送@通知人员消息。
        """
        if isinstance(notifying_officer, str):
            notifying_officer = [notifying_officer]

        mention_text = ""
        for officer in notifying_officer:
            if officer == "@all":
                mention_text += "<at user_id=\"all\">所有人</at> "
            else:
                mention_text += f"<at user_id=\"{officer}\">{officer}</at> "

        body = {
            "msg_type": "text",
            "content": {"text": f"{mention_text}\n请注意查看测试结果。"}
        }

        try:
            response = requests.post(url=webhook, json=body)
            response.raise_for_status()
            logging.info(f"飞书通知人员发送成功: {response.json()}")
        except requests.RequestException as e:
            logging.error(f"飞书通知人员发送失败: {e}")

    @staticmethod
    def send_work_wechat_results_msg(
        webhook: str,
        desc: str,
        cases_total: int,
        cases_success_total: int,
        cases_fail_total: int,
        cases_error_total: int,
        cases_skipped_total: int,
        cases_time_total: float,
        failed_cases_list: Optional[List[str]],
        cases_report_address: str
    ) -> None:
        """
        向企业微信发送测试结果 markdown 消息。
        """
        markdown_content = (
            f"**📋 {desc}**\n"
            f"> 🔢 用例总数：**{cases_total}**\n"
            f"> ✅ 成功用例数：**{cases_success_total}**\n"
            f"> 💥 失败用例数：**{cases_fail_total}**\n"
            f"> ❌ 错误用例数：**{cases_error_total}**\n"
            f"> ⏭️ 跳过用例数：**{cases_skipped_total}**\n"
            f"> ⏱️ 运行耗时：**{cases_time_total} 秒**\n"
        )

        if failed_cases_list and failed_cases_list != ["无"]:
            markdown_content += "\n**❗失败用例列表：**\n" + "\n".join([f"- {case}" for case in failed_cases_list])

        markdown_content += f"\n\n[📄 点击查看测试报告]({cases_report_address})"

        body = {
            "msgtype": "markdown",
            "markdown": {"content": markdown_content}
        }

        try:
            response = requests.post(url=webhook, json=body)
            response.raise_for_status()
            logging.info(f"企业微信测试结果卡片消息发送成功: {response.json()}")
        except requests.RequestException as e:
            logging.error(f"企业微信测试结果卡片消息发送失败: {e}")

    @staticmethod
    def send_work_wechat_notifying_officer(webhook: str, notifying_officer: List[str] = ["@all"]) -> None:
        """
        向企业微信发送 @ 提醒人员消息。
        """
        body = {
            "msgtype": "text",
            "text": {
                "mentioned_mobile_list": notifying_officer
            }
        }

        try:
            response = requests.post(url=webhook, json=body)
            response.raise_for_status()
            logging.info(f"企业微信通知人员发送成功: {response.json()}")
        except requests.RequestException as e:
            logging.error(f"企业微信通知人员发送失败: {e}")

    @staticmethod
    def get_signed_url(webhook: str, secret: str) -> str:
        """
        获取钉钉加签 URL，用于发送安全签名消息。
        """
        if not webhook or not secret:
            raise ValueError("Webhook 和 Secret 均不能为空")

        timestamp = str(round(time.time() * 1000))
        string_to_sign = f'{timestamp}\n{secret}'
        hmac_code = hmac.new(secret.encode('utf-8'), string_to_sign.encode('utf-8'), hashlib.sha256).digest()
        sign = urllib.parse.quote_plus(base64.b64encode(hmac_code).decode('utf-8'))
        signed_url = f"{webhook}&timestamp={timestamp}&sign={sign}"

        logging.info(f"[钉钉签名] timestamp: {timestamp}")
        logging.info(f"[钉钉签名] sign: {sign}")
        logging.info(f"[钉钉签名] signed_url: {signed_url}")

        return signed_url

    @staticmethod
    def send_ding_talk_results_msg(
        webhook: str,
        desc: str,
        cases_total: int,
        cases_success_total: int,
        cases_fail_total: int,
        cases_error_total: int,
        cases_skipped_total: int,
        cases_time_total: float,
        failed_cases_list: Optional[List[str]],
        cases_report_address: str
    ) -> None:
        """
        向钉钉发送测试结果 Markdown 消息。
        """
        markdown_text = (
            f"## 📋 {desc}\n\n"
            f"🔢 **用例总数**：{cases_total}\n\n"
            f"✅ **成功用例数**：{cases_success_total}\n\n"
            f"💥 **失败用例数**：{cases_fail_total}\n\n"
            f"❌ **错误用例数**：{cases_error_total}\n\n"
            f"⏭️ **跳过用例数**：{cases_skipped_total}\n\n"
            f"⏱️ **运行耗时**：{cases_time_total} 秒\n\n"
        )

        if failed_cases_list and failed_cases_list != ["无"]:
            markdown_text += f"### ❗失败用例列表：\n" + "\n".join([f"- {case}" for case in failed_cases_list]) + "\n\n"

        markdown_text += f"[📄 查看测试报告]({cases_report_address})"

        body = {
            "msgtype": "markdown",
            "markdown": {
                "title": "自动化测试结果",
                "text": markdown_text
            }
        }

        try:
            response = requests.post(url=webhook, json=body)
            response.raise_for_status()
            logging.info(f"钉钉测试结果Markdown消息发送成功: {response.json()}")
        except requests.RequestException as e:
            logging.error(f"钉钉测试结果Markdown消息发送失败: {e}")

    @staticmethod
    def send_ding_talk_notifying_officer(webhook: str, notifying_officer: List[str] = ["@all"]) -> None:
        """
        向钉钉发送 @通知人员 消息。
        """
        at_mobiles = [user for user in notifying_officer if user != "@all"]
        is_at_all = "@all" in notifying_officer

        data = {
            "msgtype": "text",
            "text": {
                "content": "请注意查看测试结果。" +
                           (" " + " ".join([f"@{user}" for user in at_mobiles]) if at_mobiles else "")
            },
            "at": {
                "atMobiles": at_mobiles,
                "isAtAll": is_at_all
            }
        }

        try:
            response = requests.post(url=webhook, json=data)
            response.raise_for_status()
            logging.info(f"钉钉通知人员发送成功: {response.json()}")
        except requests.RequestException as e:
            logging.error(f"钉钉通知人员发送失败: {e}")