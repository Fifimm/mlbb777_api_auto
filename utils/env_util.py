#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：env_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:32 
"""
import os
from dotenv import load_dotenv, set_key

# 加载 .env 文件内容到环境变量中
load_dotenv()


class EnvUtil:
    @classmethod
    def load_env(cls, file_path=None):
        """
        加载 .env 文件中的变量到环境变量中
        :param file_path: 可选，指定 .env 文件路径（默认当前目录下）
        """
        if file_path:
            load_dotenv(dotenv_path=file_path, override=True)
        else:
            load_dotenv(override=True)

    @classmethod
    def get_env_params(cls, key, default=None, file_path=None):
        """
        获取环境变量值
        :param key: 环境变量名
        :param default: 默认值
        :param file_path: 可选，指定 .env 文件路径
        :return: str 或 None
        """
        cls.load_env(file_path)
        return os.getenv(key, default)

    @classmethod
    def set_env_params(cls, file_path, key, value):
        """
        写入或更新 .env 文件中的变量
        :param file_path: .env 文件路径
        :param key: 环境变量名
        :param value: 写入的值
        :return: bool 是否写入成功
        """
        if not os.path.exists(file_path):
            open(file_path, 'w').close()

        try:
            set_key(file_path, key, value, quote_mode='never')
            print(f"{key} has been written to the env file")
            return True
        except Exception as e:
            print(f"写入环境变量失败: {e}")
            return False

    @classmethod
    def parse_notifier_officer(cls, key, default="@all", file_path=None):
        """
        将以逗号分隔的通知人字符串转为列表
        :param key: 环境变量名
        :param default: 默认通知人
        :param file_path: 可选，指定 .env 文件路径
        :return: List[str]
        """
        value = cls.get_env_params(key, default, file_path)
        officers = [v.strip() for v in value.split(",") if v.strip()]
        return officers or [default]