#!/usr/bin/env python
# -*- coding: UTF-8 -*-
"""
@Project ：mlbb777_api_auto 
@File    ：allure_log_util.py
@IDE     ：PyCharm 
@Author  ：HeWeiHua
@Date    ：2025/5/20 上午9:37 
"""
import json
import allure
from typing import Tuple, Union
from requests import PreparedRequest, Response


def safe_attach(func):
    """
    装饰器：统一捕获附加信息时的异常，防止影响测试流程。
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)  # 执行被装饰的函数
        except Exception as e:
            # 捕获异常，打印错误信息，防止测试流程中断
            print(f"[AllureLogUtil] 附加{func.__name__}失败: {e}")
    return wrapper  # 返回包装后的函数


class AllureLogUtil:
    """
    Allure 日志工具类，附加请求响应详情。
    支持异常捕获，大小截断，启用开关。
    """

    MAX_ATTACH_SIZE = 2 * 1024 * 1024  # 附加内容最大限制，2MB
    ENABLE_ATTACH = True  # 是否启用Allure附加功能，默认启用

    @staticmethod
    def _truncate_str(content: str, max_bytes: int = MAX_ATTACH_SIZE) -> str:
        """
        截断字符串内容，防止超过最大字节数限制，截断后添加提示。
        """
        encoded = content.encode('utf-8')  # 将字符串编码成utf-8字节串
        if len(encoded) > max_bytes:  # 判断字节长度是否超过最大限制
            truncated = encoded[:max_bytes].decode('utf-8', errors='ignore')  # 截断后解码，忽略错误
            return truncated + "\n\n...Content Truncated..."  # 添加截断提示
        return content  # 不超过限制则原样返回

    @staticmethod
    def attach_request_response(request: PreparedRequest, response: Response) -> None:
        """
        入口函数：附加请求和响应到Allure报告。
        """
        if not AllureLogUtil.ENABLE_ATTACH:
            return  # 如果开关关闭，直接返回不做任何附加
        AllureLogUtil._attach_request_info(request)  # 附加请求信息
        AllureLogUtil._attach_response_info(response)  # 附加响应信息

    @staticmethod
    @safe_attach  # 使用装饰器捕获异常，防止测试中断
    def _attach_request_info(request: PreparedRequest) -> None:
        headers = dict(request.headers or {})  # 将请求头转换为字典（防止None）
        body = request.body or ""  # 请求体内容，默认空字符串

        if isinstance(body, bytes):  # 如果请求体是字节类型
            try:
                body = body.decode('utf-8')  # 尝试用utf-8解码
            except UnicodeDecodeError:
                body = body.decode('latin1', errors='ignore')  # 解码失败用latin1，忽略错误
        else:
            body = str(body or "")  # 非字节类型，转字符串防止异常

        try:
            json_body = json.loads(body)  # 尝试解析请求体为JSON
            formatted_body = json.dumps(json_body, indent=2, ensure_ascii=False)  # 格式化JSON字符串
            attachment_type = allure.attachment_type.JSON  # Allure附件类型设为JSON
        except Exception:
            formatted_body = body if body else "No Body"  # 解析失败则用原字符串或提示
            attachment_type = allure.attachment_type.TEXT  # 附件类型设为纯文本

        formatted_body = AllureLogUtil._truncate_str(formatted_body)  # 可能截断过长内容

        info_str = json.dumps({
            "URL": request.url,  # 请求URL
            "Method": request.method,  # HTTP方法
            "Headers": headers  # 请求头
        }, indent=2, ensure_ascii=False)  # 格式化为JSON字符串

        allure.attach(info_str, name="Request Info", attachment_type=allure.attachment_type.JSON)
        # 附加请求基础信息到Allure，类型为JSON

        allure.attach(formatted_body, name="Request Body", attachment_type=attachment_type)
        # 附加请求体内容，类型为JSON或文本

    @staticmethod
    @safe_attach
    def _attach_response_info(response: Response) -> None:
        headers = dict(response.headers or {})  # 响应头转换为字典
        content_type = headers.get("Content-Type", "").lower()  # 取Content-Type并转小写
        elapsed = response.elapsed.total_seconds() if response.elapsed else None  # 响应耗时（秒）
        size = len(response.content or b"")  # 响应体大小（字节）

        info = {
            "Status Code": response.status_code,  # 状态码
            "Response Time (s)": elapsed,  # 响应时间
            "Response Size (bytes)": size,  # 响应体大小
            "Headers": headers  # 响应头
        }
        info_str = json.dumps(info, indent=2, ensure_ascii=False)  # 格式化响应基础信息
        allure.attach(info_str, name="Response Info", attachment_type=allure.attachment_type.JSON)
        # 附加响应基础信息到Allure

        body, attachment_type = AllureLogUtil._format_response_body(response, content_type)
        # 根据Content-Type格式化响应体内容和确定附件类型

        if isinstance(body, str):
            body = AllureLogUtil._truncate_str(body)  # 截断响应体字符串防止过大

        allure.attach(body, name="Response Body", attachment_type=attachment_type)
        # 附加响应体内容到Allure

    @staticmethod
    def _format_response_body(response: Response, content_type: str) \
            -> Tuple[Union[str, bytes], allure.attachment_type]:
        """
        根据响应 Content-Type，格式化响应体内容，并返回合适的 Allure 附件类型。
        支持 JSON、图片（PNG/JPEG）、PDF、HTML 和纯文本格式。
        """
        try:
            text = response.text  # 获取响应文本内容
            if "application/json" in content_type:
                try:
                    json_obj = json.loads(text)  # 尝试解析为JSON
                    return json.dumps(json_obj, indent=2, ensure_ascii=False), allure.attachment_type.JSON
                    # 格式化后返回JSON字符串和JSON类型
                except Exception:
                    return text, allure.attachment_type.TEXT  # 解析失败返回纯文本
            if "image/png" in content_type:
                return response.content, allure.attachment_type.PNG  # PNG图片返回二进制和PNG类型
            if any(t in content_type for t in ("image/jpeg", "image/jpg")):
                return response.content, allure.attachment_type.JPG  # JPEG/JPG图片返回二进制和JPG类型
            if "application/pdf" in content_type:
                return response.content, allure.attachment_type.PDF  # PDF返回二进制和PDF类型
            if "text/html" in content_type:
                return text, allure.attachment_type.HTML  # HTML返回文本和HTML类型
            return text, allure.attachment_type.TEXT  # 其他默认返回文本和文本类型
        except Exception:
            return response.content, allure.attachment_type.TEXT  # 出错时返回二进制和文本类型
