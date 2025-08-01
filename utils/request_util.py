#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：request_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:36 
"""
import requests
import uuid
from config.config import SYSTEM_URL
from utils.context_global_data import ContextGlobalData


class RequestUtil:
    @classmethod
    def request(cls, method: str, path: str, *, module="", headers=None, **kwargs) -> requests.Response:
        """
        企业级统一请求封装
        :param method: 请求方法 (get/post/put/delete)
        :param path: 接口路径（不含 module 前缀）
        :param module: 可选模块前缀，例如 admincenter-api
        :param headers: 额外传入的请求头
        :param kwargs: 其他 requests 支持的参数，例如 json/params
        :return: requests.Response 对象
        """
        method = method.lower()
        base_url = SYSTEM_URL.rstrip("/")
        full_path = f"/{module}/{path.lstrip('/')}" if module else f"/{path.lstrip('/')}"
        url = base_url + full_path

        # 默认 Header
        default_headers = {
            "Content-Type": "application/json",
            "trace-id": str(uuid.uuid4())[:16]  # 可用于日志追踪
        }

        # 自动添加 token
        token = ContextGlobalData.get("access_token")
        if token:
            default_headers["token"] = token

        # 合并外部 headers（不覆盖默认值）
        if headers:
            default_headers.update(headers)

        # 打印请求信息（控制在调试场景打印）
        print(f"[Request] {method.upper()} {url}")
        print(f"[Headers] {default_headers}")
        if "json" in kwargs:
            print(f"[JSON] {kwargs['json']}")
        if "params" in kwargs:
            print(f"[Params] {kwargs['params']}")

        try:
            resp = requests.request(method=method, url=url, headers=default_headers, **kwargs)
            print(f"[Response Status] {resp.status_code}")
            print(f"[Response Body] {resp.text}")
            resp.raise_for_status()
            return resp
        except requests.RequestException as e:
            print(f"[ERROR] Request Failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"[ERROR Response] {e.response.text}")
            raise
