#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto
@File    ：conftest.py
@IDE     ：PyCharm
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:21
"""

import os
import re
import threading
import time
import psutil
import pytest
import shutil
import subprocess
import platform

import requests

from utils import env_util
from dotenv import load_dotenv
from urllib.parse import urlparse
from utils.db_assert import DBAssert
from api.login_modules.login_api import LoginApi
from utils.notification_util import SendMessageUtil
from utils.context_global_data import ContextGlobalData

# =========================== Pytest Fixture 定义 ===========================

load_dotenv()

@pytest.fixture(scope="session", autouse=True)
def token():
    """
    session 级别 fixture：测试开始时自动登录，获取 token 设置为全局变量
    """
    username = os.getenv("LOGIN_USERNAME")
    password = os.getenv("LOGIN_PASSWORD")

    if not username or not password:
        raise ValueError("环境变量 LOGIN_USERNAME 或 LOGIN_PASSWORD 未配置")

    login_api = LoginApi()
    response = login_api.login(userName=username, password=password)

    json_data = response.json()
    token = json_data.get("data", {}).get("accessToken")
    if not token:
        raise Exception("登录成功但未获取到 accessToken")

    ContextGlobalData.set("access_token", token)
    return token

@pytest.fixture(scope="function", autouse=True)
def clear_context_vars():
    """每个用例前自动清理上下文变量，防止污染"""
    ContextGlobalData.clear()

@pytest.fixture()
def db_assert():
    """
    提供数据库断言工具类 DBAssert 的 Fixture。
    支持断言前后数据状态，测试后自动关闭连接。
    """
    db = DBAssert()
    yield db
    db.close()

# =========================== 全局常量与路径配置 ===========================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))  # 当前项目根目录
LOG_DIR = os.path.join(BASE_DIR, "log")                # 日志目录
RESULTS_DIR = "./report/allure-results"                # Allure 原始结果目录
ENV_KEYS = ["ENV", "TESTER"]                            # 写入 Allure 的环境变量键

# 加载通知相关环境变量
webhook = env_util.EnvUtil.get_env_params("WEBHOOK")   # 通知 URL
secret = env_util.EnvUtil.get_env_params("SECRET")     # 密钥（钉钉用）
desc = env_util.EnvUtil.get_env_params("DESCRIPTION")  # 通知标题说明
open_notifier = env_util.EnvUtil.get_env_params("OPEN_OFFICER_NOTIFICATION", "false").lower()
notifier = env_util.EnvUtil.parse_notifier_officer("NOTIFIER_OFFICER")
signed_url = SendMessageUtil.get_signed_url(webhook, secret)  # 钉钉签名地址

# =========================== 测试生命周期钩子 ===========================

@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    """
    在测试 Session 开始时执行：
    - 加载 .env 环境变量
    - 写入 Allure 报告环境信息（用于 environment.properties）
    """
    env_path = os.path.join(BASE_DIR, ".env")
    load_dotenv(dotenv_path=env_path, override=True)
    env_info = {key: os.getenv(key, "UNKNOWN") for key in ENV_KEYS}
    write_allure_environment(env_info)

def write_allure_environment(env_vars: dict, results_dir: str = RESULTS_DIR):
    """
    将指定环境变量写入 Allure 支持的 environment.properties 文件中，
    以便在 Allure 报告中展示环境说明。
    """
    os.makedirs(results_dir, exist_ok=True)
    with open(os.path.join(results_dir, "environment.properties"), "w", encoding="utf-8") as f:
        for k, v in env_vars.items():
            f.write(f"{k}={v}\n")

def pytest_configure(config):
    """
    在 Pytest 测试配置阶段记录测试开始时间，
    后续用于计算总耗时。
    """
    config.start_time = time.time()

# =========================== Allure 报告服务启动辅助函数 ===========================

def run_allure_server(results_dir):
    """
    启动 Allure 本地 Web 报告服务：
    - 自动打开浏览器
    - 返回服务地址供通知中使用
    """
    system = platform.system().lower()
    allure_path = None
    if "windows" in system:
        allure_path = shutil.which("allure.bat")
    else:
        allure_path = shutil.which("allure")

    if not allure_path:
        raise RuntimeError("找不到 allure 命令，请确认其已添加到环境变量中")

    if not os.path.exists(results_dir):
        raise FileNotFoundError(f"Allure 结果目录不存在: {results_dir}")

    cmd = [allure_path, "serve", results_dir]
    kwargs = {"stdout": subprocess.PIPE, "stderr": subprocess.STDOUT, "text": True}
    if "windows" in system:
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

    process = subprocess.Popen(cmd, **kwargs)

    pattern = re.compile(r"http://\S+:\d+/")
    for line in process.stdout:
        print(f"[Allure] {line.strip()}")
        match = pattern.search(line)
        if match:
            return match.group(0)
    return None

def kill_allure_serve():
    """
    在启动新 Allure 服务前，关闭系统中已有的 Allure serve 进程，避免端口冲突。
    """
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if 'allure' in proc.info['name'] or ('serve' in proc.info.get('cmdline', [])):
                print(f"[INFO] 终止 Allure 进程 PID: {proc.pid}")
                proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

# =========================== 通用工具函数 ===========================

def get_failed_tests_list(failed_tests, stats):
    """
    输出并返回失败的测试用例 nodeid 列表。
    """
    if failed_tests > 0:
        print("\n==== 失败用例列表 ====")
        return [print(f"- {report.nodeid}") or report.nodeid for report in stats.get("failed", [])]
    return "无"

def identify_platform(webhook_url: str) -> str:
    """
    通过 webhook 地址判断所使用的通知平台。
    支持：企业微信、钉钉、飞书。
    """
    domain = urlparse(webhook_url.split('?')[0]).netloc
    if "qyapi.weixin.qq.com" in domain:
        return "企业微信"
    elif "oapi.dingtalk.com" in domain:
        return "钉钉"
    elif "open.feishu.cn" in domain:
        return "飞书"
    return "未知平台"


###"""异步启动 allure serve（不阻塞主线程）"""
def run_allure_server_async(results_dir):
    def run():
        try:
            system = platform.system().lower()
            allure_path = shutil.which("allure.bat") if "windows" in system else shutil.which("allure")

            if not allure_path:
                print("[Allure] 未检测到 allure 命令，请确认已配置到环境变量")
                return

            if not os.path.exists(results_dir):
                print(f"[Allure] 结果目录不存在: {results_dir}")
                return

            cmd = [allure_path, "serve", results_dir]
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("[Allure] 报告服务异步启动成功")
        except Exception as e:
            print(f"[Allure] 启动失败: {e}")

    thread = threading.Thread(target=run, daemon=True)
    thread.start()

# =========================== 测试结束汇总与通知钩子 ===========================

open_allure = os.getenv("OPEN_ALLURE_SERVER", "true").lower()

def pytest_terminal_summary(terminalreporter, exitstatus):
    end_time = time.time()
    start_time = getattr(terminalreporter.config, "start_time", None)
    total_time = round(end_time - start_time, 2) if start_time else -1

    stats = terminalreporter.stats
    skipped = len(stats.get("skipped", []))
    failed = len(stats.get("failed", []))
    errored = len(stats.get("error", []))
    passed = len(stats.get("passed", []))
    total = terminalreporter._numcollected
    failed_cases = get_failed_tests_list(failed, stats)

    print(f"\n==== pytest 会话结束，耗时: {total_time:.2f} 秒 ====")
    print(f"总测试用例: {total}，成功: {passed}，失败: {failed}，错误: {errored}，跳过: {skipped}")

    # 启动 Allure（异步）
    report_address = "Allure 报告异步启动中"
    if open_allure == "true":
        run_allure_server_async(RESULTS_DIR)

    # 钉钉/飞书/企业微信通知
    try:
        if open_notifier == "true":
            platform_type = identify_platform(webhook)
            if platform_type == "企业微信":
                SendMessageUtil.send_work_wechat_results_msg(webhook, desc, total, passed, failed, errored, skipped,
                                                             total_time, failed_cases, report_address)
                SendMessageUtil.send_work_wechat_notifying_officer(webhook, notifier)
            elif platform_type == "钉钉":
                SendMessageUtil.send_ding_talk_results_msg(signed_url, desc, total, passed, failed, errored, skipped,
                                                           total_time, failed_cases, report_address)
                SendMessageUtil.send_ding_talk_notifying_officer(signed_url, notifier)
            elif platform_type == "飞书":
                SendMessageUtil.send_feishu_results_msg(webhook, desc, total, passed, failed, errored, skipped,
                                                        total_time, failed_cases, report_address)
                SendMessageUtil.send_feishu_notifying_officer(webhook, notifier)
            else:
                print("[通知] 未识别的平台类型，请检查 webhook")
    except Exception as e:
        print(f"[通知] 发送失败: {e}")

# =========================== 执行定时任务 ===========================

taskcenter_url = env_util.EnvUtil.get_env_params("TASKCENTER_URL")   # 任务调度中心 URL
cookies = env_util.EnvUtil.get_env_params("XXL_JOB_LOGIN_IDENTITY")     # cookies
trigger_jobs_flag = env_util.EnvUtil.get_env_params("TRIGGER_JOBS_BEFORE_TEST", "false").lower()

# 调度任务 ID 列表（可自行添加多个）
job_ids = [42, 41, 40, 39, 38, 37, 36, 35, 34]  # 示例

# Cookie 复制自 curl，注意及时更新 XXL_JOB_LOGIN_IDENTITY
COOKIE = {
    "xxljob_adminlte_settings": "on",
    "XXL_JOB_LOGIN_IDENTITY": cookies
}

HEADERS = {
    'Accept': 'application/json, text/javascript, */*; q=0.01',
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
    'Origin': 'http://16.163.193.136:8096',
    'Referer': 'http://16.163.193.136:8096/taskcenter-admin/jobinfo',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'X-Requested-With': 'XMLHttpRequest'
}

def trigger_job(job_id):
    data = {
        'id': str(job_id),
        'executorParam': '',
        'addressList': ''
    }
    try:
        res = requests.post(taskcenter_url, data=data, headers=HEADERS, cookies=COOKIE, verify=False, timeout=10)
        print(f"🔁 触发任务 {job_id} 状态码: {res.status_code}，响应: {res.text}")
    except Exception as e:
        print(f"❌ 触发任务 {job_id} 异常: {e}")

def trigger_all_jobs():
    print("✨ 正在触发定时调度任务...")
    for job_id in job_ids:
        trigger_job(job_id)

@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    if trigger_jobs_flag == "true":
        print("[INFO] 准备执行定时任务触发器")
        trigger_all_jobs()
    else:
        print("[INFO] 检测到 TRIGGER_JOBS_BEFORE_TEST=false，跳过定时任务触发")


# def pytest_terminal_summary(terminalreporter, exitstatus):
#     """
#     Pytest 测试完成后执行的钩子函数：
#     - 统计测试结果（成功/失败/跳过等）
#     - 启动 Allure 报告服务
#     - 推送飞书/钉钉/企业微信通知
#     """
#
#     end_time = time.time()
#     start_time = getattr(terminalreporter.config, "start_time", None)
#     if start_time:
#         total_time = round(end_time - start_time, 2)
#     else:
#         total_time = -1
#         print("[WARN] 未能获取测试开始时间，耗时计算失败。")
#
#     print(f"\n仅测试会话运行耗时: {total_time:.2f} 秒" if total_time != -1 else "\n无法计算测试耗时")
#     print("\n==== pytest 会话结束 ====")
#
#     stats = terminalreporter.stats
#     skipped = len(stats.get("skipped", []))
#     failed = len(stats.get("failed", []))
#     errored = len(stats.get("error", []))
#     passed = len(stats.get("passed", []))
#     total = terminalreporter._numcollected
#     failed_cases = get_failed_tests_list(failed, stats)
#
#     print("\n==== 测试统计 ====")
#     print(f"总测试用例数量: {total}")
#     print(f"成功: {passed}\n失败: {failed}\n错误: {errored}\n跳过: {skipped}")
#
#     if exitstatus == 0:
#         print("所有测试通过！")
#     elif exitstatus == 1:
#         print("有测试失败，请检查日志！")
#     elif exitstatus == 2:
#         print("测试用例未被正确收集，请检查路径或语法错误！")
#     elif exitstatus == 3:
#         print("测试被手动中断！")
#     else:
#         print("未知错误，请检查配置或环境问题。")
#
#     report_address = "Allure 服务未启动"
#     if open_allure == "true":
#         try:
#             print("\n[Allure] 尝试启动 Allure 报告服务...")
#             report_address = run_allure_server(RESULTS_DIR)
#             if report_address:
#                 print(f"[Allure] 报告地址: {report_address}")
#             else:
#                 print("[Allure] 未能提取到报告地址，可能启动失败。")
#                 report_address = "Allure 服务启动失败"
#         except Exception as e:
#             print(f"[Allure] 启动失败，异常信息: {repr(e)}")
#             report_address = "Allure 服务启动失败"
#     else:
#         print("[Allure] 检测到 OPEN_ALLURE_SERVER=false，跳过本地报告服务启动。")
#
#     try:
#         if open_notifier == "true":
#             platform = identify_platform(webhook)
#             if platform == "企业微信":
#                 SendMessageUtil.send_work_wechat_results_msg(webhook, desc, total, passed, failed, errored, skipped,
#                                                              total_time, failed_cases, report_address)
#                 SendMessageUtil.send_work_wechat_notifying_officer(webhook, notifier)
#             elif platform == "钉钉":
#                 SendMessageUtil.send_ding_talk_results_msg(signed_url, desc, total, passed, failed, errored, skipped,
#                                                            total_time, failed_cases, report_address)
#                 SendMessageUtil.send_ding_talk_notifying_officer(signed_url, notifier)
#             elif platform == "飞书":
#                 SendMessageUtil.send_feishu_results_msg(webhook, desc, total, passed, failed, errored, skipped,
#                                                         total_time, failed_cases, report_address)
#                 SendMessageUtil.send_feishu_notifying_officer(webhook, notifier)
#             else:
#                 print("未知的平台 -> 仅支持：企业微信、钉钉、飞书，请配置正确的 webhook！")
#     except Exception as e:
#         print(f"测试结果通知失败, 错误信息: {e}")



# #!/usr/bin/env python
# # -*- coding: UTF-8 -*-
# """
# @Project ：mlbb777_api_auto
# @File    ：conftest.py
# @IDE     ：PyCharm
# @Author  ：HeWeiHua
# @Date    ：2025/5/20 上午9:21
# """
#
# import os
# import re
# import time
# import psutil
# import pytest
# import shutil
# import subprocess
# import platform
#
# from utils import env_util
# from dotenv import load_dotenv
# from urllib.parse import urlparse
# from utils.db_assert import DBAssert
# from api.login_modules.login_api import LoginApi
# from utils.notification_util import SendMessageUtil
# from utils.context_global_data import ContextGlobalData
#
# # =========================== Pytest Fixture 定义 ===========================
#
# load_dotenv()
#
# @pytest.fixture(scope="session", autouse=True)
# def token():
#     username = os.getenv("LOGIN_USERNAME")
#     password = os.getenv("LOGIN_PASSWORD")
#
#     if not username or not password:
#         raise ValueError("环境变量 LOGIN_USERNAME 或 LOGIN_PASSWORD 未配置")
#
#     login_api = LoginApi()
#     response = login_api.login(userName=username, password=password)
#
#     json_data = response.json()
#     token = json_data.get("data", {}).get("accessToken")
#     if not token:
#         raise Exception("登录成功但未获取到 accessToken")
#
#     ContextGlobalData.set("access_token", token)
#     return token
#
# @pytest.fixture(scope="function", autouse=True)
# def clear_context_vars():
#     ContextGlobalData.clear()
#
# @pytest.fixture()
# def db_assert():
#     db = DBAssert()
#     yield db
#     db.close()
#
# # =========================== 全局常量与路径配置 ===========================
#
# BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# LOG_DIR = os.path.join(BASE_DIR, "log")
# RESULTS_DIR = "./report/allure-results"
# ENV_KEYS = ["ENV", "TESTER"]
#
# webhook = env_util.EnvUtil.get_env_params("WEBHOOK")
# secret = env_util.EnvUtil.get_env_params("SECRET")
# desc = env_util.EnvUtil.get_env_params("DESCRIPTION")
# open_notifier = env_util.EnvUtil.get_env_params("OPEN_OFFICER_NOTIFICATION", "false").lower()
# notifier = env_util.EnvUtil.parse_notifier_officer("NOTIFIER_OFFICER")
# signed_url = SendMessageUtil.get_signed_url(webhook, secret)
#
# # =========================== 测试生命周期钩子 ===========================
#
# @pytest.hookimpl(tryfirst=True)
# def pytest_sessionstart(session):
#     env_path = os.path.join(BASE_DIR, ".env")
#     load_dotenv(dotenv_path=env_path, override=True)
#     env_info = {key: os.getenv(key, "UNKNOWN") for key in ENV_KEYS}
#     write_allure_environment(env_info)
#
# def write_allure_environment(env_vars: dict, results_dir: str = RESULTS_DIR):
#     os.makedirs(results_dir, exist_ok=True)
#     with open(os.path.join(results_dir, "environment.properties"), "w", encoding="utf-8") as f:
#         for k, v in env_vars.items():
#             f.write(f"{k}={v}\n")
#
# def pytest_configure(config):
#     config.start_time = time.time()
#
# # =========================== Allure 报告服务启动辅助函数 ===========================
#
# def run_allure_server(results_dir):
#     system = platform.system().lower()
#     allure_path = shutil.which("allure.bat") if "windows" in system else shutil.which("allure")
#
#     if not allure_path:
#         raise RuntimeError("找不到 allure 命令，请确认其已添加到环境变量中")
#
#     if not os.path.exists(results_dir):
#         raise FileNotFoundError(f"Allure 结果目录不存在: {results_dir}")
#
#     cmd = [allure_path, "serve", results_dir]
#     kwargs = {"stdout": subprocess.PIPE, "stderr": subprocess.STDOUT, "text": True, "bufsize": 1}
#     if "windows" in system:
#         kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
#
#     process = subprocess.Popen(cmd, **kwargs)
#
#     pattern = re.compile(r"http://\\S+:\\d+/")
#     url = None
#
#     for _ in range(10):
#         line = process.stdout.readline()
#         if not line:
#             break
#         print(f"[Allure] {line.strip()}")
#         match = pattern.search(line)
#         if match:
#             url = match.group(0)
#             break
#
#     return url or "Allure 服务启动失败"
#
# def kill_allure_serve():
#     for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
#         try:
#             if 'allure' in (proc.info['name'] or '').lower() or ('serve' in proc.info.get('cmdline', [])):
#                 print(f"[INFO] 终止 Allure 进程 PID: {proc.pid}")
#                 proc.kill()
#         except (psutil.NoSuchProcess, psutil.AccessDenied):
#             continue
#
# # =========================== 通用工具函数 ===========================
#
# def get_failed_tests_list(failed_tests, stats):
#     if failed_tests > 0:
#         print("\n==== 失败用例列表 ====")
#         return [print(f"- {report.nodeid}") or report.nodeid for report in stats.get("failed", [])]
#     return "无"
#
# def identify_platform(webhook_url: str) -> str:
#     domain = urlparse(webhook_url.split('?')[0]).netloc
#     if "qyapi.weixin.qq.com" in domain:
#         return "企业微信"
#     elif "oapi.dingtalk.com" in domain:
#         return "钉钉"
#     elif "open.feishu.cn" in domain:
#         return "飞书"
#     return "未知平台"
#
# # =========================== 测试结束汇总与通知钩子 ===========================
#
# open_allure = os.getenv("OPEN_ALLURE_SERVER", "true").lower()
#
# def pytest_terminal_summary(terminalreporter, exitstatus):
#     end_time = time.time()
#     start_time = getattr(terminalreporter.config, "start_time", None)
#     if start_time:
#         total_time = round(end_time - start_time, 2)
#     else:
#         total_time = -1
#         print("[WARN] 未能获取测试开始时间，耗时计算失败。")
#
#     print(f"\n仅测试会话运行耗时: {total_time:.2f} 秒" if total_time != -1 else "\n无法计算测试耗时")
#     print("\n==== pytest 会话结束 ====")
#
#     stats = terminalreporter.stats
#     skipped = len(stats.get("skipped", []))
#     failed = len(stats.get("failed", []))
#     errored = len(stats.get("error", []))
#     passed = len(stats.get("passed", []))
#     total = terminalreporter._numcollected
#     failed_cases = get_failed_tests_list(failed, stats)
#
#     print("\n==== 测试统计 ====")
#     print(f"总测试用例数量: {total}")
#     print(f"成功: {passed}\n失败: {failed}\n错误: {errored}\n跳过: {skipped}")
#
#     if exitstatus == 0:
#         print("所有测试通过！")
#     elif exitstatus == 1:
#         print("有测试失败，请检查日志！")
#     elif exitstatus == 2:
#         print("测试用例未被正确收集，请检查路径或语法错误！")
#     elif exitstatus == 3:
#         print("测试被手动中断！")
#     else:
#         print("未知错误，请检查配置或环境问题。")
#
#     report_address = "Allure 服务未启动"
#     if open_allure == "true":
#         try:
#             print("\n[Allure] 尝试启动 Allure 报告服务...")
#             report_address = run_allure_server(RESULTS_DIR)
#             if report_address:
#                 print(f"[Allure] 报告地址: {report_address}")
#             else:
#                 print("[Allure] 未能提取到报告地址，可能启动失败。")
#                 report_address = "Allure 服务启动失败"
#         except Exception as e:
#             print(f"[Allure] 启动失败，异常信息: {repr(e)}")
#             report_address = "Allure 服务启动失败"
#     else:
#         print("[Allure] 检测到 OPEN_ALLURE_SERVER=false，跳过本地报告服务启动。")
#
#     try:
#         if open_notifier == "true":
#             platform = identify_platform(webhook)
#             if platform == "企业微信":
#                 SendMessageUtil.send_work_wechat_results_msg(webhook, desc, total, passed, failed, errored, skipped,
#                                                              total_time, failed_cases, report_address)
#                 SendMessageUtil.send_work_wechat_notifying_officer(webhook, notifier)
#             elif platform == "钉钉":
#                 SendMessageUtil.send_ding_talk_results_msg(signed_url, desc, total, passed, failed, errored, skipped,
#                                                            total_time, failed_cases, report_address)
#                 SendMessageUtil.send_ding_talk_notifying_officer(signed_url, notifier)
#             elif platform == "飞书":
#                 SendMessageUtil.send_feishu_results_msg(webhook, desc, total, passed, failed, errored, skipped,
#                                                         total_time, failed_cases, report_address)
#                 SendMessageUtil.send_feishu_notifying_officer(webhook, notifier)
#             else:
#                 print("未知的平台 -> 仅支持：企业微信、钉钉、飞书，请配置正确的 webhook！")
#     except Exception as e:
#         print(f"测试结果通知失败, 错误信息: {e}")
