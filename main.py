import logging
import logging.handlers
import re
from config.config import LOG_FILE_PATH, LOG_LEVEL, district_names
from core.db_operate import create_weather_table
from core.scheduler import weather_spider_task, run_scheduler
from core.export_weather_data import export_weather_data
from query import query_interface
import os


def init_logging():
    """
    初始化日志配置
    """
    # 确保logs目录存在
    log_dir = os.path.dirname(LOG_FILE_PATH)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"创建日志目录成功: {log_dir}")

    # 定义日志格式
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    # 配置日志记录器
    logger = logging.getLogger()
    logger.setLevel(LOG_LEVEL)

    # 避免重复添加处理器
    if logger.handlers:
        return

    # 1.文件处理器（按文件大小分割，保留历史日志）
    file_handler = logging.handlers.RotatingFileHandler(
        filename=LOG_FILE_PATH,
        maxBytes=10 * 1024 * 1024,  # 单个日志文件最大10MB
        backupCount=5,  # 保留5个备份文件
        encoding="utf-8",
    )
    file_handler.setFormatter(logging.Formatter(log_format, date_format))

    # 2. 控制台处理器（输出到标准输出）
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(log_format, date_format))

    # 给日志器添加处理器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def display_menu():
    """
    显示主菜单
    """
    print("\n" + "=" * 60)
    print(" " * 15 + "中国天气网7天天气定时爬虫")
    print("=" * 60)
    print("1. 立即爬取一次天气数据")
    print("2. 启动定时爬取服务（后台运行）")
    print("3. 启动数据查询服务")
    print("4. 导出数据")
    print("5. 退出程序")
    print("=" * 60)


# --- 拆分每个菜单的逻辑为独立函数 ---
def crawl_weather_once():
    """菜单1:立即爬取一次天气数据"""
    logger = logging.getLogger(__name__)
    print("\n正在立即爬取天气数据")
    logger.info("用户选择立即爬取一次天气数据")
    weather_spider_task()
    print("\n爬取任务完成!按任意键返回主菜单...")
    input()


def start_scheduler():
    """菜单2:启动定时爬取服务（后台运行）"""
    logger = logging.getLogger(__name__)
    print("\n正在启动定时爬取服务...")
    print("提示:按Ctrl+C可终止爬取服务")
    logger.info("用户选择启动定时爬取服务")
    run_scheduler()
    print("\n爬取任务完成!按任意键返回主菜单...")
    input()


def start_query_service():
    """菜单3:启动数据查询服务"""
    logger = logging.getLogger(__name__)
    print("\n正在启动数据查询服务...")
    logger.info("用户选择启动数据查询服务")
    query_interface()
    print("\n查询服务完成!按任意键返回主菜单...")
    input()


def export_weather_data_handler():
    """菜单4:导出数据"""
    logger = logging.getLogger(__name__)
    print("\n正在导出数据...")
    logger.info("用户选择导出数据")

    input_district = input(
        "请输入您需要导出的区县名称（多个区县用逗号、空格、顿号或顿号隔开）："
    )
    input_districts = [
        district.strip() for district in re.split(r",\s|,|、", input_district)
    ]
    matched_names = []
    invalid_names = []
    for district in input_districts:
        if district in district_names:
            matched_names.append(district)
        elif district + "市" in district_names:
            matched_names.append(district + "市")
        else:
            invalid_names.append(district)

    # 显示匹配结果
    print("\n" + "=" * 60)
    if matched_names:
        print(f"✓ 匹配成功的区县（{len(matched_names)}个）：{', '.join(matched_names)}")
    if invalid_names:
        print(f"✗ 匹配失败的区县（{len(invalid_names)}个）：{', '.join(invalid_names)}")
    print("=" * 60)

    if not matched_names:
        print("\n⚠️ 没有匹配到任何有效的区县名称")
        print(f"可输入的区县名称包括：{', '.join(district_names[:10])}...")
        input("按任意键返回主菜单...")
        return
    export_weather_data(export_type="csv", district_name=matched_names)
    logger.info(f"用户导出数据: {', '.join(matched_names)}")
    print("\n数据导出完成!按任意键返回主菜单...")
    input()


def exit_program():
    """菜单5:退出程序"""
    logger = logging.getLogger(__name__)
    print("\n正在退出程序...")
    logger.info("用户选择退出程序")


def main():
    """
    主程序入口
    """
    # 1. 初始化日志配置
    init_logging()
    logger = logging.getLogger(__name__)

    try:
        # 2. 欢迎信息
        logger.info("=" * 50)
        logger.info("欢迎使用 中国天气网7天天气定时爬虫")
        logger.info("=" * 50)

        # 3. 创建天气数据表（首次运行自动创建）
        create_table_result = create_weather_table()
        if not create_table_result:
            logger.error("数据表创建失败，程序无法继续运行")
            input("按任意键退出...")
            exit(1)

        # 4. 菜单循环（核心：只做分发，不做具体逻辑）
        menu_handler = {
            "1": crawl_weather_once,
            "2": start_scheduler,
            "3": start_query_service,
            "4": export_weather_data_handler,
            "5": exit_program,
        }
        while True:
            display_menu()
            choice = input("请选择操作 (1/2/3/4/5): ").strip()
            logger.info(f"用户选择操作: {choice}")

            if choice in menu_handler:
                if choice == "5":
                    menu_handler[choice]()
                    break
                else:
                    menu_handler[choice]()
            else:
                print("\n⚠️ 无效选择，请输入1-5之间的数字")
                logger.warning(f"用户输入无效选择: {choice}")
                input("按任意键返回主菜单...")
                continue
    except KeyboardInterrupt:
        logger.info("用户通过Ctrl+C终止程序")
        print("\n程序已终止")
    except Exception as e:
        logger.error(f"程序运行失败：{str(e)}", exc_info=True)
        print(f"程序运行失败：{str(e)}")
        input("按任意键退出...")
        exit(1)


if __name__ == "__main__":
    main()
