import logging
import logging.handlers
from config.config import LOG_FILE_PATH, LOG_LEVEL
from core.db_operate import create_weather_table
from core.scheduler import run_scheduler
import os


def init_logging():
    """
    初始化日志配置
    """
    # 确保logs目录存在
    log_dir = os.path.dirname(LOG_FILE_PATH)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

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


if __name__ == "__main__":
    # 1. 初始化日志
    init_logging()
    logger = logging.getLogger(__name__)

    try:
        # 2. 欢迎信息
        logger.info("=" * 50)
        logger.info("中国天气网7天天气定时爬虫 - 爬取服务")
        logger.info("=" * 50)

        # 3. 创建天气数据表（首次运行自动创建）
        create_table_result = create_weather_table()
        if not create_table_result:
            logger.error("数据表创建失败，程序无法继续运行")
            exit(1)

        # 4. 启动定时任务调度器
        logger.info("定时爬取服务已启动，按Ctrl+C可终止程序运行...")
        run_scheduler()

    except KeyboardInterrupt:
        logger.info("用户终止程序，定时爬取服务停止运行")
    except Exception as e:
        logger.error(f"爬取服务启动失败：{str(e)}", exc_info=True)
        exit(1)
