import requests
import time
import random
from bs4 import BeautifulSoup
from typing import Optional, Dict, List
from config.config import USER_AGENTS
import logging

logger = logging.getLogger(__name__)
# 定义请求头，随机选择User-Agent
HEADERS = {"User-Agent": random.choice(USER_AGENTS)}


def make_request_with_retry(
    url: str, max_retries: int = 3
) -> Optional[requests.Response]:
    """
    带重试机制的HTTP请求
    """
    retry_count = 0

    while retry_count < max_retries:
        try:
            logger.info(f"请求页面：{url} (重试: {retry_count}/{max_retries})")
            response = requests.get(url=url, headers=HEADERS, timeout=20)
            response.encoding = "utf-8"
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            retry_count += 1
            logger.warning(f"请求失败，{retry_count}秒后重试：{str(e)}")
            if retry_count >= max_retries:
                logger.error(f"请求失败，已达最大重试次数：{str(e)}")
                return None
            time.sleep(retry_count)  # 递增延迟


def validate_response_content(response_text: str, min_length: int = 100) -> bool:
    """
    验证响应内容是否有效
    """
    if not response_text or len(response_text) < min_length:
        logger.error(f"返回内容过少: {len(response_text) if response_text else 0} 字符")
        return False
    return True


def parse_date(data_tag) -> Optional[str]:
    """解析日期"""
    if not data_tag:
        return None
    date_text = data_tag.get_text().strip()
    if not date_text:
        logger.warning("获取日期失败")
    return date_text


def parse_weather_status(weather_status_tag) -> Optional[str]:
    """解析天气情况"""
    if not weather_status_tag:
        return None
    status_text = weather_status_tag.get_text().strip()
    if not status_text:
        logger.warning("获取天气情况失败")
    return status_text


def parse_temperature(temp_range_tag) -> Dict[str, Optional[str]]:
    """解析温度范围"""
    temp_data = {"max_temp": None, "min_temp": None}

    if temp_range_tag:
        max_temp_span = temp_range_tag.find("span")
        min_temp_i = temp_range_tag.find("i")

        if max_temp_span:
            temp_data["max_temp"] = max_temp_span.get_text().strip().replace("℃", "")
        if min_temp_i:
            temp_data["min_temp"] = min_temp_i.get_text().strip().replace("℃", "")

    if not temp_data["max_temp"] or not temp_data["min_temp"]:
        logger.warning("获取温度范围失败")

    return temp_data


def parse_wind(wind_tag) -> Optional[str]:
    """解析风力信息"""
    if not wind_tag:
        return None

    wind_spans = wind_tag.find_all("span", title=True)
    wind_directions = [span["title"] for span in wind_spans]

    wind_i = wind_tag.find("i")
    wind_speed = wind_i.get_text().strip() if wind_i else ""

    wind_info = "转".join(wind_directions) + wind_speed
    if not wind_info:
        logger.warning("获取风力失败")

    return wind_info


def extract_weather_item(weather_item, district_name: str) -> Dict:
    """
    从单个天气项中提取数据
    """
    single_weather = {"district_name": district_name}

    # 解析各个字段
    data_tag = weather_item.find("h1")
    single_weather["date"] = parse_date(data_tag)

    weather_status_tag = weather_item.find("p", class_="wea")
    single_weather["weather_status"] = parse_weather_status(weather_status_tag)

    temp_range_tag = weather_item.find("p", class_="tem")
    temp_data = parse_temperature(temp_range_tag)
    single_weather.update(temp_data)

    wind_tag = weather_item.find("p", class_="win")
    single_weather["wind"] = parse_wind(wind_tag)

    return single_weather


def find_weather_data_container(soup) -> Optional[list]:
    """查找天气数据容器"""
    container = soup.find("ul", class_="t clearfix")
    if container:
        return container.find_all("li")
    return None


def get_7d_weather(weather_target_url: str, district_name: str) -> Optional[List[Dict]]:
    """
    爬取目标区县未来7天天气数据并进行清洗
    """
    try:
        # 1. 发送请求
        response = make_request_with_retry(weather_target_url)
        if not response:
            return None

        # 2. 验证响应内容
        if not validate_response_content(response.text):
            return None

        # 3. 解析HTML
        soup = BeautifulSoup(response.text, "lxml")

        # 4. 查找天气数据
        weather_items = find_weather_data_container(soup)
        if not weather_items:
            logger.error("未找到未来7天天气数据,可能页面结构发生变化")
            return None

        # 5. 提取和清洗数据
        result_weather = []
        for item in weather_items:
            weather_data = extract_weather_item(item, district_name)
            result_weather.append(weather_data)

        logger.info(f"成功爬取未来7天天气数据,共{len(result_weather)}条记录")
        return result_weather

    except Exception as e:
        logger.error(f"解析天气数据失败：{str(e)}", exc_info=True)
        return None
