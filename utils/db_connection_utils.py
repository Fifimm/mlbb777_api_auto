#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：db_connection_utils.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午11:04 
"""
import pymysql
import logging

from config.config import DB_CONFIG


class DBUtil:
    """
    数据库操作工具类，封装常用查询和执行功能。
    """

    def __init__(self, db_key="main"):
        config = DB_CONFIG[db_key]
        self.conn = pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config['database'],
            charset='utf8mb4'
        )
        self.cursor = self.conn.cursor(pymysql.cursors.DictCursor)
        logging.info("✅ 数据库连接成功")

    # def __init__(self):
    #     self.conn = pymysql.connect(
    #         host=DB_CONFIG['host'],
    #         port=DB_CONFIG['port'],
    #         user=DB_CONFIG['user'],
    #         password=DB_CONFIG['password'],
    #         database=DB_CONFIG['database'],
    #         charset='utf8mb4'
    #     )
    #     self.cursor = self.conn.cursor(pymysql.cursors.DictCursor)
    #     logging.info("✅ 数据库连接成功")

    def fetch_one(self, sql: str) -> dict | None:
        """
        执行 SQL 并返回单条结果

        :param sql: 查询语句
        :return: 字典格式的单条记录或 None
        """
        logging.info(f"执行 SQL：{sql}")
        self.cursor.execute(sql)
        return self.cursor.fetchone()

    def fetch_all(self, sql: str) -> list[dict]:
        """
        执行 SQL 并返回所有结果

        :param sql: 查询语句
        :return: 字典格式的结果列表
        """
        logging.info(f"执行 SQL：{sql}")
        self.cursor.execute(sql)
        return self.cursor.fetchall()

    def execute(self, sql: str) -> None:
        """
        执行写操作 SQL 并提交事务

        :param sql: SQL 语句
        """
        logging.info(f"执行 SQL：{sql}")
        self.cursor.execute(sql)
        self.conn.commit()

    def close(self) -> None:
        """关闭游标和连接"""
        self.cursor.close()
        self.conn.close()
        logging.info("✅ 数据库连接已关闭")


# DBUtil.fetch_one()