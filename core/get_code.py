import csv
import logging
from typing import List

logger = logging.getLogger(__name__)


def load_city_code_csv(file_path: str) -> List[List[str]]:
    """
    加载城市编码CSV文件
    :param file_path:CSV文件路径
    :return:包含城市名称和编码的二维列表
    """
    cities_list = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            # 创建CSV读取器，跳过表头
            csv_reader = csv.reader(f)
            next(csv_reader)  # 跳过第一行表头
            for row in csv_reader:
                # 确保每一行有四个字段，避免数据异常
                if len(row) == 4:
                    province, city, district, code = row
                    cities_list.append([province, city, district, code])
            print(f"加载成功{len(cities_list)}个城市编码数据")
            return cities_list
    except FileNotFoundError:
        logger.error(f"城市编码文件{file_path}不存在")
        return []
    except Exception as e:
        logger.error(f"加载csv失败:{str(e)}")
        return []


def get_district(cities_list):
    """
    从城市列表中提取所有区县名称
    :param city_list: 包含城市名称和编码的二维列表
    :return: 包含所有区县名称的列表
    """
    district_names = [district[2] for district in cities_list]
    return district_names


def get_district_code(cities_list):
    """
    从城市列表中提取所有区县编码
    :param city_list: 包含城市名称和编码的二维列表
    :return: 包含所有区县编码的列表
    """
    district_codes = [district[3] for district in cities_list]
    return district_codes
