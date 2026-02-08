import schedule
import time
from core.crawler import get_7d_weather
from core.db_operate import insert_weather_data
from config.config import SCHEDULE_TIME, district_names, weather_target_urls
import logging

# 配置日志
logger = logging.getLogger(__name__)


def weather_spider_task():
    """
    天气爬虫任务
    1. 从网站获取7天天气数据
    2. 插入数据库
    3. 导出天气数据
    """
    logger.info("=" * 50)
    logger.info("开始执行天气爬虫任务")
    logger.info("=" * 50)

    total_cities = len(district_names)
    success_count = 0
    failure_count = 0

    for index, (weather_target_url, district_name) in enumerate(
        zip(weather_target_urls, district_names)
    ):
        logger.info(f"[{index + 1}/{total_cities}] 开始爬取 {district_name} 的天气数据")
        try:
            # 1. 爬取天气数据
            weather_data = get_7d_weather(weather_target_url, district_name)
            if not weather_data:
                logger.error(f"{district_name} 爬取天气数据失败")
                failure_count += 1
                continue

            # 2. 插入数据库
            insert_result = insert_weather_data(weather_data)
            if insert_result:
                logger.info(f"{district_name} 天气数据插入成功")
                success_count += 1
            else:
                logger.error(f"{district_name} 天气数据插入失败")
                failure_count += 1
        except Exception as e:
            logger.error(f"{district_name} 处理失败: {str(e)}", exc_info=True)
            failure_count += 1
        finally:
            # 添加小延迟，避免请求过于频繁
            import time

            time.sleep(1)

    logger.info("=" * 50)
    logger.info("天气爬虫任务执行完成")
    logger.info(f"成功: {success_count}, 失败: {failure_count}")
    logger.info("=" * 50)


def run_scheduler():
    """
    启动定时任务调度器
    """
    # 配置定时任务（每天指定时间执行）
    schedule.every().day.at(SCHEDULE_TIME).do(weather_spider_task)

    logger.info(f"定时任务已启动，将每天{SCHEDULE_TIME}自动执行天气爬虫任务")
    logger.info("按Ctrl+C可终止程序运行...")

    # 保持程序运行，轮询定时任务
    while True:
        try:
            schedule.run_pending()
            time.sleep(60)  # 每分钟轮询一次，减少CPU占用
        except KeyboardInterrupt:
            logger.info("用户终止程序，定时任务停止运行")
            exit(0)
        except Exception as e:
            logger.error(f"定时任务调度器异常:{str(e)}", exc_info=True)
            time.sleep(60)
