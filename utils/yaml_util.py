#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：yaml_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午11:15 
"""
import os

import yaml
from pathlib import Path


class ReadYamlFileUtil:
    """
    YAML 文件读取工具类，用于加载 YAML 文件并提取指定字段，
    返回适用于 pytest 参数化格式的数据。
    """

    @classmethod
    def load_yaml_data_as_tuples(cls, yaml_path, *fields):
        """
        读取 YAML 文件内容，并将指定字段的数据提取为元组形式的列表，
        用于 pytest 的参数化测试。

        :param yaml_path: str | Path
            YAML 文件路径
        :param fields: str
            要提取的字段名，可变参数，顺序决定返回元组的顺序
        :return: list[tuple]
            返回值为 [(), (), ...] 形式的字段组合列表
        """
        yaml_file = Path(yaml_path)

        # 判断 YAML 文件是否存在
        if not yaml_file.exists():
            raise FileNotFoundError(f"YAML 文件不存在: {yaml_path}")

        # 读取并解析 YAML 内容
        with open(yaml_file, encoding='utf-8') as f:
            data = yaml.safe_load(f)

        result = []

        # 如果 YAML 数据是列表结构
        if isinstance(data, list):
            for item in data:
                result.append(tuple(item[field] for field in fields))

        # 如果 YAML 数据是字典结构
        elif isinstance(data, dict):
            for _, item in data.items():
                result.append(tuple(item[field] for field in fields))

        # 如果 YAML 结构不支持
        else:
            raise TypeError("YAML 数据必须是 list 或 dict 格式")

        return result


    @staticmethod
    def read_yaml(file_path):
        """
        读取 YAML 文件
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"找不到 YAML 文件: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
