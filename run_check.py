#! /usr/bin/env python3
import os
import sys


def run_command(cmd, desc):
    """执行系统命令，并处理执行结果"""
    print(f"\n==={desc}===")
    # 执行命令，获取返回码(0=成功，非0=失败)
    exit_code = os.system(cmd)
    # Windows系统下，os.system返回值为命令执行结果的高8位
    # 所以需要右移8位才能得到正确的返回码
    if os.name == "nt":
        exit_code >>= 8
    if exit_code == 0:
        print(f"命令执行成功: {cmd}")
    else:
        print(f"命令执行失败({exit_code}): {cmd}")
        sys.exit(exit_code)


if __name__ == "__main__":
    # Windows下设置终端编码为utf-8，避免中文显示问题
    if os.name == "nt":
        os.system("chcp 65001 > nul")
    # 执行flake8检查
    run_command("flake8 .", "运行flake8检查")
    try:
        # 1. 执行autoflake自动移除未使用的导入
        run_command(
            "autoflake --remove-all-unused-imports -i .", "自动移除未使用的导入"
        )
        run_command(
            "autoflake --in-place --remove-unused-variables --remove-all-unused-imports .",
            "自动移除未使用的变量",
        )
        # 2. 执行black格式化代码
        run_command("black .", "代码格式化(black)")
        # 3. 执行flake8检查代码风格
        run_command("flake8 .", "代码风格检查(flake8)")

        print("\n === 所有检查通过 ===\n")
    except Exception as e:
        print(f"\n === 检查过程中出现错误: {str(e)} ===\n")
        sys.exit(1)
