# 接口自动化测试项目

## 📌 项目简介
本项目基于 `pytest` 测试框架，结合 `requests`、`allure` 等工具，实现对接口的自动化测试。
支持多环境配置、断言封装、测试报告生成及三方通知（钉钉）。


🛠️ 技术栈
Python 3.10+
Pytest
Allure
Requests
dotenv
logging（日志模块）
企业通知：钉钉


---

## 🗂️ 项目结构
MIbInterfaceProject/
│
├── api/ # API相关代码
├── data/ # 数据文件
├── log/ # 日志文件
├── report/ # 测试报告
├── testcase/ # 测试用例
├── utils/ # 工具类
├── .env # 环境变量配置
├── .gitignore # Git忽略文件
├── config.py # 配置文件
├── conftest.py # pytest配置
├── pytest.ini # pytest配置文件
├── README.md # 自述文件
├── requirements.txt# 依赖包
├── run_pytest.py # 定时运行测试脚本
└── test.py # 测试脚本
---


🚀 运行方式
# 运行所有用例
pytest
# 指定目录运行
pytest testcases/
# 生成 Allure 测试报告
pytest --clean-alluredir --alluredir=./report/allure-results
# 启动 Allure 报告服务（临时查看）
allure serve report/allure-results


📄 .env 环境变量示例
# 项目地址
SYSTEM_URL=http://test.idbattleplat.com:9000
# 系统cookie
SESSION=eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJhZG1pbjMzMyIsImlwIjoiMTM3LjIyMC40MC4xODkiLCJjcmVhdGVkVGltZSI6MTc0NzMwMTE4NTczMCwidXNlcklkIjoxMTEsImNoYW5uZWxfaWQiOjIsImNoYW5uZWxfYWRtaW5fZmxhZyI6dHJ1ZSwib2ZmaWNpYWxfY2hhbm5lbF9mbGFnIjp0cnVlLCJleHAiOjE3NDczODc1ODV9.1t8ujlSiRhk_uT13qrmTEqdj0L4lbtgazApsDJ2BPHU
# 各平台 webhook 地址（钉钉、企业微信、飞书）
WEBHOOK=https://oapi.dingtalk.com/robot/send?access_token=bfd17bca66a34da5aede591e3ce24629d601df2f4964235312851017f79c9490
# 钉钉专用签名秘钥
SECRET=SECf179161e661a9c5b90d96553fe9870cbbb4a39f98c1f0392aec5a8bdbe22c4b1
# 是否开启机器人通知（true/false）
OPEN_OFFICER_NOTIFICATION=false
# 被艾特的人员
NOTIFIER_OFFICER=@all
# 发送人员通知的标题
DESCRIPTION=Mlbb777接口自动化通知
# 访问测试报告的地址
DOCUMENT_CENTER=http://test.idbattleplat.com:9000/
# 数据库连接
DB_HOST=18.166.187.210
DB_PORT=3306
DB_USER=root
DB_PASSWORD=brlgame-test~!@#$%^&*
DB_NAME=Mib
DB_CHARSET=utf8
# 执行此次测试的人员姓名（用于 Allure 报告中展示）
TESTER=HeWeiHua
# 当前测试环境（如：测试环境、预发布环境、生产环境等）
ENV=Test


📤 通知推送（可选）
测试完成后自动将测试报告地址和统计信息发送至钉钉、企业微信或飞书。
配置位于 .env 文件中：
# 各平台 webhook 地址（钉钉、企业微信、飞书）
WEBHOOK=https://oapi.dingtalk.com/robot/send?access_token=bfd17bca66a34da5aede591e3ce24629d601df2f4964235312851017f79c9490
