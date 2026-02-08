import pandas as pd
import sqlite3
from datetime import datetime
import os
import logging
from config.config import WEATHER_TABLE_NAME, EXPORT_DATA_PATH, DB_FILE_PATH

# 日志配置
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

DB_NAME = DB_FILE_PATH


def export_weather_data(export_type="csv", output_path=None, district_name=None):
    """
    导出天气数据到指定格式文件
    :param export_type: 导出类型（csv）
    :param output_path: 输出文件路径
    :param district_name: 区县名称（可选）
    :return: None
    """
    # 1.生成默认输出路径
    if output_path is None:
        timestamp = datetime.now().strftime("%Y-%m-%d")
        if export_type == "excel":
            filename = f"exported_weather_data_{timestamp}.xlsx"
        else:
            filename = f"exported_weather_data_{timestamp}.{export_type}"
        # 确保导出目录存在
        os.makedirs(EXPORT_DATA_PATH, exist_ok=True)
        output_path = os.path.join(EXPORT_DATA_PATH, filename)

    # 2. 连接数据库，构建查询SQL
    conn = sqlite3.connect(DB_NAME)
    # 基础查询SQL
    query = f"SELECT * FROM {WEATHER_TABLE_NAME}"
    # 构建筛选条件
    filters = []
    params = []
    if district_name:
        if isinstance(district_name, list):
            if len(district_name) > 0:
                placeholders = ",".join(["?"] * len(district_name))
                filters.append(f"district_name IN ({placeholders})")
                params.extend(district_name)
        else:
            filters.append("district_name = ?")
            params.append(district_name)
    # 拼接筛选条件
    if filters:
        query += " WHERE " + " AND ".join(filters)

    try:
        # 3. 读取数据库数据到DataFrame
        df = pd.read_sql(query, conn, params=params)

        if df.empty:
            logger.info("⚠️ 没有符合条件的数据可导出")
            return None

        # 4. 导出为指定格式
        if export_type.lower() == "csv":
            df.to_csv(output_path, index=False, encoding="utf-8-sig")
            logger.info(f"成功导出 {len(df)} 条数据到 {output_path}")
        elif export_type.lower() == "excel":
            df.to_excel(output_path, index=False, engine="openpyxl")
            logger.info(f"成功导出 {len(df)} 条数据到 {output_path}")
        else:
            logger.error(f"不支持的导出类型: {export_type}")

        return output_path
    except Exception as e:
        logger.error(f"导出数据到{output_path}时出错: {e}")
        return None

    finally:
        conn.close()
