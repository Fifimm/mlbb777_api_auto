#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：faker_utils.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午11:11 
"""
import random
import uuid
import time
from datetime import datetime
from faker import Faker


class FakerDataUtil:
    """
    Faker 数据工具类：生成各种模拟用户信息、地址、组织结构等。
    """
    faker = Faker("zh-CN")  # 中文环境

    @classmethod
    def faker_user_name(cls) -> str:
        """生成唯一用户姓名"""
        return cls.faker.unique.name()

    @classmethod
    def faker_phone_number(cls) -> str:
        """生成手机号"""
        return cls.faker.phone_number()

    @classmethod
    def faker_ssn(cls) -> str:
        """生成身份证号码"""
        return cls.faker.ssn()

    @classmethod
    def faker_random_text(cls, length: int = 20) -> str:
        """生成随机文本"""
        return cls.faker.text(max_nb_chars=length)

    @classmethod
    def faker_company(cls) -> str:
        """生成公司名称"""
        return cls.faker.company()

    @classmethod
    def faker_department(cls) -> str:
        """生成学院/系/中心名称"""
        school = random.choice([
            "电子信息", "土木建筑", "工商管理", "外国语言", "美术",
            "经济管理", "通信管理", "软件与工程"
        ])
        dept_type = random.choice(["学院", "系", "中心", "研究所"])
        return f"{school}{dept_type}"

    @classmethod
    def faker_group(cls) -> str:
        """生成研究小组名称"""
        prefix = random.choice([
            "人工智能", "大数据", "区块链", "图像识别", "机器学习",
            "生物医学", "环境科学", "计算机网络", "材料工程", "自动化控制"
        ])
        suffix = random.choice(["研究组", "课题组", "实验室", "研发中心", "小组"])
        return f"{prefix}{suffix}"

    @classmethod
    def faker_address(cls) -> str:
        """生成地址信息"""
        return cls.faker.address()

    @classmethod
    def random_generate_integer(cls, min_num: int = 1, max_num: int = 1000) -> int:
        """生成指定范围内的整数"""
        return random.randint(min_num, max_num)

    @classmethod
    def random_generate_true_or_false(cls) -> bool:
        """随机生成 True 或 False"""
        return bool(random.getrandbits(1))

    @classmethod
    def faker_email(cls) -> str:
        """生成唯一邮箱地址"""
        return cls.faker.unique.email()

    @classmethod
    def faker_province(cls) -> str:
        """生成省份"""
        return cls.faker.province()

    @classmethod
    def faker_job(cls) -> str:
        """生成职位"""
        return cls.faker.job()

    @classmethod
    def faker_password(
            cls,
            length: int = 8,
            special_chars: bool = True,
            digits: bool = True,
            upper_case: bool = True,
            lower_case: bool = True
    ) -> str:
        """生成复杂密码"""
        return cls.faker.unique.password(
            length=length,
            special_chars=special_chars,
            digits=digits,
            upper_case=upper_case,
            lower_case=lower_case
        )

    @classmethod
    def faker_string(cls) -> str:
        """生成唯一字符串"""
        return cls.faker.unique.pystr()

    @classmethod
    def faker_number(cls) -> int:
        """生成整数"""
        return cls.faker.pyint()

    @classmethod
    def faker_ipv4(cls) -> str:
        """生成IPv4地址"""
        return cls.faker.ipv4()

    @classmethod
    def faker_url(cls) -> str:
        """生成URL地址"""
        return cls.faker.url()

    @classmethod
    def faker_copyright(cls, company_name: str = "上海xxx网络科技有限公司") -> str:
        """
        生成版权信息

        :param company_name: 公司名称（可自定义）
        :return: 版权字符串，例如：© 2025 上海xxx网络科技有限公司. All rights reserved.
        """
        year = datetime.now().year
        return f"© {year} {company_name}. All rights reserved."

    @classmethod
    def faker_uuid(cls) -> str:
        """生成唯一 UUID"""
        return str(uuid.uuid4())

    @classmethod
    def faker_image_url(cls, width: int = 640, height: int = 480) -> str:
        """生成随机图片链接，可指定大小"""
        return f"https://placekitten.com/{width}/{height}"

    @classmethod
    def faker_bank_card(cls) -> str:
        """生成银行卡号（假数据，仅供测试）"""
        return cls.faker.credit_card_number(card_type="mastercard")

    @classmethod
    def faker_license_plate(cls) -> str:
        """生成中国风格车牌号，例如：沪A-12345"""
        province_prefix = random.choice(["沪", "京", "粤", "川", "浙", "苏", "鲁", "豫"])
        letter = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        number = cls.faker.bothify(text="#####")
        return f"{province_prefix}{letter}-{number}"

    @classmethod
    def faker_date(cls, pattern: str = "%Y-%m-%d") -> str:
        """生成日期，可自定义格式"""
        return cls.faker.date(pattern=pattern)

    @classmethod
    def faker_timestamp(cls) -> int:
        """生成当前时间戳（秒级）"""
        return int(time.time())

    @classmethod
    def faker_gender(cls) -> str:
        """随机返回性别：男 或 女"""
        return random.choice(["男", "女"])

    @classmethod
    def faker_education(cls) -> str:
        """随机返回学历"""
        return random.choice(["小学", "初中", "高中", "大专", "本科", "硕士", "博士"])

    @classmethod
    def faker_pdf_filename(cls) -> str:
        """生成带时间戳的 PDF 文件名"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"document_{timestamp}.pdf"
