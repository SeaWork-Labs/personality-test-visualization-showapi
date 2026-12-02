#!/usr/bin/env python3
"""
性格测试数据可视化图生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --prompt "关于爱好、价值观、行为偏好的自我描述"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse

# 性格测试数据可视化工作流的 flow_id
FLOW_ID = "6a8d12093c51f241670033a7"


def execute_task(
    prompt: str,
    visual_style: str = "莫兰迪扁平插画",
    aspect_ratio: str = "1:1",
    mode: str = "sync"
) -> dict:
    """
    执行性格测试数据可视化图生成任务

    Args:
        prompt: 用户关于爱好、价值观、世界观、日常行为偏好等的自我描述（必填）
        visual_style: 构图视觉风格，可选 莫兰迪扁平插画/清新水彩手绘/商务极简线框/复古粉笔板书
        aspect_ratio: 结果图构图比例，可选 1:1, 3:4, 4:3, 16:9, 9:16
        mode: 调用模式 async 或 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = f"https://route.showapi.com/flow/execute/{FLOW_ID}"
    headers = {
        "Content-Type": "application/json"
    }

    # 3. 构建请求体
    payload = {
        "prompt": prompt,
        "visual_style": visual_style,
        "aspect_ratio": aspect_ratio
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="性格测试数据可视化图生成 - 执行任务")
    parser.add_argument("--prompt", "-p", required=True,
                        help="用户关于爱好、价值观、世界观、日常行为偏好等的自我描述")
    parser.add_argument("--visual-style", "-s", default="莫兰迪扁平插画",
                        choices=["莫兰迪扁平插画", "清新水彩手绘", "商务极简线框", "复古粉笔板书"],
                        help="构图视觉风格，默认莫兰迪扁平插画")
    parser.add_argument("--aspect-ratio", "-a", default="1:1",
                        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
                        help="结果图构图比例，默认1:1")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式（推荐，仅返回 task_id，不阻塞等待）")

    args = parser.parse_args()

    result = execute_task(
        prompt=args.prompt,
        visual_style=args.visual_style,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()