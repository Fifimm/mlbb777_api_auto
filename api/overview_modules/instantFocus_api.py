#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto
@File    : test_instantFocus.py
@IDE     ：PyCharm
@Author  ：fyf
@Date    ：2025/7/23 下午9:05
"""

from utils.request_util import RequestUtil


class InstantFocusApi:
    """
    即时关注接口封装类
    """

    def __init__(self):
        self.module = 'admincenter-api'
        self.path = '/operationsOverview/getInstantFocus'

    def get_instant_focus(self, parent_channel_id="", channel_id_list=None):
        """
        调用即时关注接口
        :param parent_channel_id: 父渠道ID
        :param channel_id_list: 渠道ID列表
        """
        if channel_id_list is None:
            channel_id_list = []

        data = {
            "parentChannelId": parent_channel_id,
            "channelIdList": channel_id_list
        }

        return RequestUtil.request(
            method="post",
            module=self.module,
            path=self.path,
            json=data
        )

