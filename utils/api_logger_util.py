#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：api_logger_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:38 
"""
import logging
import json
import requests
import threading
import queue
import uuid

from datetime import datetime
from colorama import Fore, Style, init
from logging.handlers import TimedRotatingFileHandler
from config.config import LOG_LEVEL, LOG_DIR, MAX_BODY_LENGTH, DINGTALK_WEBHOOK


# ✅ 初始化 colorama，仅在终端输出才需要
init(autoreset=True)

# 日志队列
_log_queue = queue.Queue()


class _QueueHandler(logging.Handler):
    def emit(self, record):
        _log_queue.put(record)


class _QueueListener(threading.Thread):
    def __init__(self, handler):
        super().__init__(daemon=True)
        self.handler = handler
        self.start()

    def run(self):
        while True:
            record = _log_queue.get()
            self.handler.handle(record)


class ApiLoggerUtil:
    _logger = None
    _listener = None

    @classmethod
    def _init_logger(cls):
        if cls._logger:
            return

        cls._logger = logging.getLogger("api_logger")
        cls._logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
        cls._logger.propagate = False

        log_file = LOG_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"
        file_formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] - %(message)s", "%Y-%m-%d %H:%M:%S")
        file_handler = TimedRotatingFileHandler(
            filename=log_file,
            when="midnight",
            interval=1,
            backupCount=7,
            encoding='utf-8'
        )
        file_handler.setFormatter(file_formatter)

        if not cls._logger.handlers:
            cls._logger.addHandler(_QueueHandler())
            cls._listener = _QueueListener(file_handler)

    @classmethod
    def _truncate(cls, text):
        if not text:
            return ""
        return text if len(text) <= MAX_BODY_LENGTH else text[:MAX_BODY_LENGTH] + "\n...（内容过长已截断）"

    @classmethod
    def _send_ding_alert(cls, msg):
        if not DINGTALK_WEBHOOK:
            return
        try:
            data = {"msgtype": "text", "text": {"content": msg[:2048]}}
            requests.post(DINGTALK_WEBHOOK, json=data, timeout=5)
        except Exception as e:
            cls._logger.debug(f"钉钉告警发送失败: {e}")

    @classmethod
    def logger(cls, response: requests.Response, trace_id=None):
        cls._init_logger()

        try:
            request = response.request
            method = request.method
            url = request.url
            trace_id = trace_id or uuid.uuid4().hex[:8]
            elapsed_ms = response.elapsed.total_seconds() * 1000

            # 请求体
            body = request.body or ""
            if hasattr(body, "decode"):
                body = body.decode("utf-8", errors="ignore")
            try:
                body = json.dumps(json.loads(body), indent=2, ensure_ascii=False)
            except Exception:
                pass
            body = cls._truncate(body)

            # 响应体
            resp_body = response.text or ""
            try:
                resp_body = json.dumps(json.loads(resp_body), indent=2, ensure_ascii=False)
            except Exception:
                pass
            resp_body = cls._truncate(resp_body)

            log_content = (
                f"\n{'=' * 60}\n"
                f"TraceID   : {trace_id}\n"
                f"请求方法  : {method}\n"
                f"请求地址  : {url}\n"
                f"请求耗时  : {elapsed_ms:.2f} ms\n"
                f"请求体    :\n{body}\n"
                f"{'-' * 60}\n"
                f"响应状态码: {response.status_code}\n"
                f"响应体    :\n{resp_body}\n"
                f"{'=' * 60}\n"
            )
            cls._logger.info(log_content)

            # 控制台彩色日志
            label = 10
            lines = [
                f"{Fore.CYAN}{'=' * 60}",
                f"{Fore.GREEN}{'TraceID'.ljust(label)}: {trace_id}",
                f"{Fore.GREEN}{'方法'.ljust(label)}: {method}",
                f"{Fore.GREEN}{'地址'.ljust(label)}: {url}",
                f"{Fore.GREEN}{'耗时(ms)'.ljust(label)}: {elapsed_ms:.2f}",
                f"{Fore.GREEN}{'请求体'.ljust(label)}:\n{Fore.WHITE}{body}",
                f"{Fore.GREEN}{'-' * 60}",
                f"{Fore.GREEN}{'响应状态'.ljust(label)}: {response.status_code}",
                f"{Fore.GREEN}{'响应体'.ljust(label)}:\n{Fore.WHITE}{resp_body}",
                f"{Fore.CYAN}{'=' * 60}{Style.RESET_ALL}\n",
            ]
            print("\n".join(lines))

            if response.status_code >= 500:
                cls._send_ding_alert(
                    f"[接口异常告警]\nTraceID: {trace_id}\n方法: {method}\n地址: {url}\n状态码: {response.status_code}\n耗时: {elapsed_ms:.2f}ms"
                )

        except Exception as e:
            print(f"{Fore.RED}日志记录失败: {e}{Style.RESET_ALL}")

