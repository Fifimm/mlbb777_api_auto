#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：membership_level_api.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/6/26 下午4:22 
"""
import requests
import json

from config.config import SYSTEM_URL
from utils.context_global_data import ContextGlobalData
from utils.env_util import EnvUtil
from utils.request_util import RequestUtil


class MemberApi:

    def __init__(self):
        self.module = 'admincenter-api'
        self.path_add = '/autoTier/addAutoTier'
        self.path_update = '/autoTier/update'
        self.path_delete = '/autoTier/delete'
        self.path_search = '/autoTier/searchAutoTierPage'

    def create_auto_level(self, tier_name, amount, desc):
        """
        创建自动等级
        """
        data = {
            "tierName": tier_name,
            "tierRechargeAmounts": amount,
            "tierDesc": desc
        }
        return RequestUtil.request(
            method="post",
            module=self.module,
            path=self.path_add,
            json=data
        )

    def update_auto_level(self, id, tier_name, amount, desc):
        '''
        编辑自动层级
        '''
        data = {
            "id": id,
            "tierName": tier_name,
            "tierRechargeAmounts": amount,
            "tierDesc": desc
        }
        return RequestUtil.request(
            method="post",
            module = self.module,
            path = self.path_update,
            json = data
        )

    def delete_auto_level(self, ids):
        '''
        删除自动层级
        '''
        data = {
            "ids": ids
        }
        return RequestUtil.request(
            method="post",
            module=self.module,
            path=self.path_delete,
            json=data
        )

    def search_auto_level(self, pageNum ,pageSize):
        '''
        获取自动层级列表
        '''
        data = {
            "pageNum": pageNum,
            "pageSize": pageSize
        }
        return RequestUtil.request(
            method="post",
            module=self.module,
            path=self.path_search,
            json=data
        )

    def getId(self, pageNum ,pageSize ,tier_name):
        '''
        获取自动层级的id
        '''
        res_id = self.search_auto_level(pageNum, pageSize)
        data = json.loads(res_id.text)
        records = data["data"]["records"]

        tier_id = None
        for record in records:
            if record["tierName"] == tier_name:
                tier_id = record["id"]
                break

        return tier_id


# if __name__ == '__main__':
#
#     # 先登录，设置token
#     login_api = LoginApi()
#     login_api.login("admin333", "@java1808")
#
#     create_auto_level_Api = MemberApi()
#     res = create_auto_level_Api.create_auto_level('最强王者', 0.01, '最强王者')
#     print(res.json())
