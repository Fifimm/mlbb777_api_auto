#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：run_tests.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:22 
"""
import os
import shutil
import pytest


def run_tests():
    # 清理 Allure 结果目录
    allure_result_dir = "./report/allure-results"
    if os.path.exists(allure_result_dir):
        shutil.rmtree(allure_result_dir)
        print(f"[INFO] 清理目录：{allure_result_dir}")

    # 构建 pytest 命令参数
    pytest_args = [
        "--clean-alluredir",
        f"--alluredir={allure_result_dir}",
        "testcase"  # 指定测试用例目录
    ]

    # 运行 pytest
    exit_code = pytest.main(pytest_args)
    print(f"[INFO] 测试执行完成，退出码：{exit_code}")
    return exit_code


if __name__ == "__main__":
    run_tests()
