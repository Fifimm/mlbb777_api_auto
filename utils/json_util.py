#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：json_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午11:14 
"""
import json


def get_data(filepath: str) -> list:
    """
    读取指定路径的 JSON 文件，并将其中的每条数据转换为元组，返回包含所有元组的列表。

    :param filepath: JSON 文件路径
    :return: 包含所有元组数据的列表
    """
    list_data = []  # 用于存储转换后的数据

    # 使用 with 打开文件，自动管理文件关闭
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)  # 读取 JSON 数据，返回列表或字典

        for json_data in data:
            # 将每条数据的值转换为元组并添加到列表
            t = tuple(json_data.values())
            list_data.append(t)

    return list_data
