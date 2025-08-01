#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：google_otp_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:40 
"""
import base64
import struct
import time
import hmac
import hashlib


class GoogleOtpUtil:
    @staticmethod
    def get_hotp_token(secret: str, intervals_no: int) -> int:
        """
        根据 HOTP 算法生成一次性验证码。

        :param secret: base32 编码的密钥字符串
        :param intervals_no: 当前时间间隔编号（例如，时间戳除以30）
        :return: 6 位数字验证码
        """
        key = base64.b32decode(secret, casefold=True)
        msg = struct.pack(">Q", intervals_no)
        hmac_digest = hmac.new(key, msg, hashlib.sha1).digest()
        offset = hmac_digest[19] & 0x0F
        code = (struct.unpack(">I", hmac_digest[offset:offset + 4])[0] & 0x7FFFFFFF) % 1000000
        return code

    @classmethod
    def get_totp_token(cls, secret: str) -> str:
        """
        生成基于时间的动态口令（TOTP）。

        :param secret: base32 编码的密钥字符串
        :return: 6 位字符串验证码（不足前面补零）
        """
        intervals_no = int(time.time()) // 30
        return f"{cls.get_hotp_token(secret, intervals_no):06d}"
