#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：config.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:45 
"""
from pathlib import Path

from dotenv import load_dotenv
from utils import env_util

# ======================== 环境变量加载 ========================

# ✅ 加载 .env 文件中的环境变量
load_dotenv()

# ✅ 当前激活的运行环境（如 Test、PreProd），默认使用 Test 环境
ENV = env_util.EnvUtil.get_env_params("ENV", default="Test").capitalize()
PREFIX = ENV.upper()  # ✅ 构造带前缀的变量名，如 TEST_SYSTEM_URL


# ======================== 工具方法 ========================

# ✅ 环境变量键名生成器（带环境前缀）
def env_key(key: str):
    return f"{PREFIX}_{key}"


# ======================== 接口配置 ========================

# ✅ 当前环境下的接口基础地址
SYSTEM_URL = env_util.EnvUtil.get_env_params(env_key("SYSTEM_URL"))

# ✅ 登录验证码密钥（TOTP 动态种子）
LOGIN_SECRET_KEY = env_util.EnvUtil.get_env_params(env_key("LOGIN_SECRET_KEY"))

# ✅ 登录 token 或 session 示例（部分接口需要身份认证）
TOKEN = env_util.EnvUtil.get_env_params(env_key("SESSION"))


# ======================== 日志配置 ========================

# ✅ 日志等级（默认 INFO）
LOG_LEVEL = env_util.EnvUtil.get_env_params("LOG_LEVEL", "INFO").upper()

# ✅ 日志中最大请求/响应体长度（超过将被截断）
MAX_BODY_LENGTH = int(env_util.EnvUtil.get_env_params("MAX_BODY_LENGTH", "3000"))

# ✅ 日志保存目录（支持自定义目录路径）
LOG_DIR = Path(env_util.EnvUtil.get_env_params("LOG_DIR", "log"))

# ✅ 钉钉通知 Webhook（用于接口异常自动告警）
DINGTALK_WEBHOOK = env_util.EnvUtil.get_env_params("WEBHOOK")

# ✅ 自动创建日志目录（目录不存在时自动创建）
LOG_DIR.mkdir(exist_ok=True)


# ======================== 数据库配置 ========================

# ✅ 数据库连接配置（根据当前环境自动读取）
DB_CONFIG = {
    "main":{
        "host":     env_util.EnvUtil.get_env_params(env_key("DB_HOST")),      # 数据库主机地址
        "port":     int(env_util.EnvUtil.get_env_params(env_key("DB_PORT"))), # 数据库端口号
        "user":     env_util.EnvUtil.get_env_params(env_key("DB_USER")),      # 数据库用户名
        "password": env_util.EnvUtil.get_env_params(env_key("DB_PASSWORD")),  # 数据库密码
        "database": env_util.EnvUtil.get_env_params(env_key("DB_NAME")),      # 数据库名称
        "charset":  env_util.EnvUtil.get_env_params(env_key("DB_CHARSET")),   # 字符集（如 utf8）
    },
    "backup":{
        "host":     env_util.EnvUtil.get_env_params(env_key("DB_HOST")),      # 数据库主机地址
        "port":     int(env_util.EnvUtil.get_env_params(env_key("DB_PORT"))), # 数据库端口号
        "user":     env_util.EnvUtil.get_env_params(env_key("DB_USER")),      # 数据库用户名
        "password": env_util.EnvUtil.get_env_params(env_key("DB_PASSWORD")),  # 数据库密码
        "database": env_util.EnvUtil.get_env_params(env_key("DB2_NAME")),      # 数据库名称
        "charset":  env_util.EnvUtil.get_env_params(env_key("DB_CHARSET")),   # 字符集（如 utf8）
    }
}

# DB_CONFIG = {
#         "host":     env_util.EnvUtil.get_env_params(env_key("DB_HOST")),      # 数据库主机地址
#         "port":     int(env_util.EnvUtil.get_env_params(env_key("DB_PORT"))), # 数据库端口号
#         "user":     env_util.EnvUtil.get_env_params(env_key("DB_USER")),      # 数据库用户名
#         "password": env_util.EnvUtil.get_env_params(env_key("DB_PASSWORD")),  # 数据库密码
#         "database": env_util.EnvUtil.get_env_params(env_key("DB_NAME")),      # 数据库名称
#         "charset":  env_util.EnvUtil.get_env_params(env_key("DB_CHARSET")),   # 字符集（如 utf8）
#     }