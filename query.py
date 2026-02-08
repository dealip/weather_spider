import logging
import logging.handlers
from config.config import LOG_FILE_PATH, LOG_LEVEL, district_names
from core.db_operate import (
    create_weather_table,
    query_weather_data,
    get_last_update_time,
)
from core.visualization import plot_weather_data
import os
from datetime import datetime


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

    # 2. 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(log_format, date_format))

    # 给日志器添加处理器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def display_weather_data(weather_data):
    """
    格式化显示天气数据
    """
    if not weather_data:
        print("未查询到数据")
        return

    print(f"\n{'=' * 80}")
    print(f"查询到 {len(weather_data)} 条天气数据")
    print(f"{'=' * 80}")

    for idx, item in enumerate(weather_data, 1):
        print(f"\n【记录 {idx}】")
        print(f"区县名称: {item.get('district_name', 'N/A')}")
        print(f"日期: {item.get('date', 'N/A')}")
        print(f"天气状况: {item.get('weather_status', 'N/A')}")
        print(f"最高温度: {item.get('max_temp', 'N/A')}℃")
        print(f"最低温度: {item.get('min_temp', 'N/A')}℃")
        print(f"风力风向: {item.get('wind', 'N/A')}")
        print(f"记录时间: {item.get('create_time', 'N/A')}")
        print(f"{'-' * 80}")


def check_database_update_status():
    """
    检查数据库更新状态
    """
    current_time = datetime.now()
    last_update_time = get_last_update_time()
    if last_update_time:
        # 解析最后更新时间
        try:
            last_update = datetime.strptime(last_update_time, "%Y-%m-%d %H:%M:%S")
            # 检查最后更新时间是否是今天
            if last_update.date() != current_time.date():
                print(
                    f"\n⚠️  今日还未更新数据库，该数据库上次更新时间为：{last_update_time}"
                )
        except ValueError:
            logger.warning(f"无法解析最后更新时间：{last_update_time}")
    else:
        print("\n⚠️  数据库中暂无数据")
        logger.warning("数据库中暂无数据")


def query_interface():
    """
    查询交互界面
    """

    while True:
        print("\n" + "=" * 50)
        print("天气数据查询系统")
        print("=" * 50)
        print("1. 按区县名称查询")
        print("2. 查询所有数据")
        print("3. 退出查询系统")
        print("=" * 50)

        choice = input("请选择操作 (1/2/3): ").strip()

        if choice == "1":
            input_name = input("请输入要查询的区县名称（回车返回主菜单）: ").strip()
            if not input_name:
                continue
            # 智能匹配区县名称
            matched_name = None
            if input_name in district_names:
                matched_name = input_name
            elif input_name + "市" in district_names:
                matched_name = input_name + "市"
            else:
                print(f"您输入的区县名称 '{input_name}' 不在列表中")
                print(
                    f"提示：可输入的区县名称包括：{', '.join(district_names[:10])}..."
                )
                continue

            # 检查数据库更新状态
            check_database_update_status()
            weather_data = query_weather_data(matched_name)
            display_weather_data(weather_data)
            # 绘制区县天气数据的折线图
            plot_weather_data(matched_name)
        elif choice == "2":
            limit = input("请输入要查询的记录数（默认7条）: ").strip()
            try:
                limit = int(limit) if limit else 7
            except ValueError:
                limit = 7

            # 检查数据库更新状态
            check_database_update_status()
            weather_data = query_weather_data(limit=limit)
            display_weather_data(weather_data)

        elif choice == "3":
            print("退出查询系统")
            break

        else:
            print("无效的选择，请重新输入")


if __name__ == "__main__":
    # 1. 初始化日志
    init_logging()
    logger = logging.getLogger(__name__)

    try:
        # 2. 欢迎信息
        logger.info("=" * 50)
        logger.info("中国天气网7天天气定时爬虫 - 查询服务")
        logger.info("=" * 50)

        # 3. 创建天气数据表（首次运行自动创建）
        create_table_result = create_weather_table()
        if not create_table_result:
            logger.error("数据表创建失败，程序无法继续运行")
            exit(1)

        # 4. 启动查询交互界面
        query_interface()

    except KeyboardInterrupt:
        logger.info("用户终止程序，查询服务停止运行")
    except Exception as e:
        logger.error(f"查询服务启动失败：{str(e)}", exc_info=True)
        exit(1)
