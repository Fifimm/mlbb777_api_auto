#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：context_global_data.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/6/26 下午3:31 
"""
from contextvars import ContextVar
from threading import Lock


class ContextGlobalData:
    """
    企业级全局上下文变量管理类（线程/协程安全）
    - 支持存储 token、user_id 等接口参数
    - 在并发测试或异步环境中，每个线程/协程拥有独立上下文数据
    - 底层基于 contextvars + 线程锁实现
    """

    _data = {}        # 存储 key -> ContextVar 实例映射
    _tokens = {}      # 存储 key -> set() 操作返回的 Token（用于恢复上下文状态）
    _lock = Lock()    # 线程锁，确保线程安全操作（创建 ContextVar / 清理）

    @classmethod
    def set(cls, key: str, value):
        """
        设置一个上下文变量（仅当前线程/协程可见）
        :param key: 变量名（如 'token'）
        :param value: 变量值（如 token 字符串）
        """
        with cls._lock:
            if key not in cls._data:
                cls._data[key] = ContextVar(key)  # 第一次设置，创建新的 ContextVar
            token = cls._data[key].set(value)     # 设置变量值，并记录 token
            cls._tokens[key] = token              # 存储 token 用于后续 reset 恢复

    @classmethod
    def get(cls, key: str, default=None):
        """
        获取某个上下文变量的值（当前上下文有效）
        :param key: 变量名
        :param default: 默认值（如果未设置该变量）
        :return: 变量值 或 default
        """
        var = cls._data.get(key)
        if not var:
            return default
        try:
            return var.get()  # 获取当前上下文中的变量值
        except LookupError:
            return default     # 如果当前上下文没有设置该变量，返回默认值

    @classmethod
    def clear(cls):
        """
        清空所有上下文变量（当前线程/协程）
        - 使用 reset(token) 恢复上下文变量到 set() 之前的状态
        - 注意：清空仅影响当前线程/协程，不会影响其他上下文
        """
        with cls._lock:
            for key, var in cls._data.items():
                token = cls._tokens.get(key)
                if token:
                    try:
                        var.reset(token)  # 恢复变量状态（相当于删除 set 的值）
                    except Exception:
                        pass
            cls._tokens.clear()  # 清空 token 存储
