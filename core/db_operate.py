import sqlite3
from config.config import DB_FILE_PATH, WEATHER_TABLE_NAME
import os
import logging

# 配置日志
logger = logging.getLogger(__name__)


def get_db_connection():
    """
    获取SQLite数据库连接
    :return:sqlite3.Connection对象,失败返回None
    """
    try:
        # 确保db目录存在（如果不存在则创建）
        db_dir = os.path.dirname(DB_FILE_PATH)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
            logger.info(f"创建db目录成功: {db_dir}")

        # 连接SQLite数据库（文件不存在则自动创建）
        conn = sqlite3.connect(DB_FILE_PATH)
        # 设置行工厂，使查询结果可以通过列名访问（类似字典）
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        logger.error(f"获取数据库连接失败: {str(e)}")
        return None


def create_weather_table():
    """
    创建天气数据表（如果不存在）
    :return:成功返回True,失败返回False
    """
    conn = None
    try:
        conn = get_db_connection()
        if not conn:
            logger.error("无法获取数据库连接，无法创建天气数据表")
            return False
        cursor = conn.cursor()

        # 定义数据表结构（核心字段：区县、日期、天气、最高温、最低温、风力、创建时间）
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {WEATHER_TABLE_NAME} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            district_name text not null,
            date text not null,
            weather_status text,
            max_temp real,
            min_temp real,
            wind text,
            create_time timestamp default current_timestamp
        );

        -- 创建唯一索引，避免同一区县同一天重复插入数据（去重核心）
        create unique index if not exists idx_district_date on {WEATHER_TABLE_NAME} (district_name,date);
        """

        # 执行SQL语句
        cursor.executescript(create_table_sql)
        conn.commit()
        logger.info(f"天气数据表{WEATHER_TABLE_NAME}创建/验证成功（已存在则跳过）")
        return True
    except Exception as e:
        logger.error(f"创建天气数据表失败：{str(e)}", exc_info=True)
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            conn.close()
            logger.info("数据库连接已关闭")


def insert_weather_data(weather_data_list):
    """
    批量插入天气数据到SQLite数据库(先删除旧数据，再插入新数据)
    :param weather_data_list:结构化天气数据列表(来自crawler.py)
    :return:成功返回True,失败返回False
    """
    if not weather_data_list or not isinstance(weather_data_list, list):
        logger.error("插入的天气数据为空或格式错误")
        return False
    conn = None
    try:
        conn = get_db_connection()
        if not conn:
            logger.error("无法获取数据库连接，无法插入天气数据")
            return False

        cursor = conn.cursor()

        # 先查询当前记录数
        cursor.execute(f"SELECT COUNT(*) FROM {WEATHER_TABLE_NAME}")
        current_count = cursor.fetchone()[0]
        logger.info(f"当前数据表{WEATHER_TABLE_NAME}记录数: {current_count}")

        # 获取所有要插入的区县名称
        district_names_to_update = set()
        for weather_item in weather_data_list:
            district_name = weather_item.get("district_name", "")
            if district_name:
                district_names_to_update.add(district_name)

        # 先删除这些区县的旧数据
        if district_names_to_update:
            delete_sql = f"DELETE FROM {WEATHER_TABLE_NAME} WHERE district_name IN ({','.join(['?' for _ in district_names_to_update])})"
            cursor.execute(delete_sql, list(district_names_to_update))
            deleted_count = cursor.rowcount
            logger.info(f"已删除{deleted_count}条旧数据，准备插入新数据")

        # 定义插入SQL语句
        insert_sql = f"""
        INSERT INTO {WEATHER_TABLE_NAME}(
            district_name,date,weather_status,max_temp,min_temp,wind
        )VALUES(?,?,?,?,?,?);
        """

        # 批量处理数据(转换为元组列表，适配executemany)
        insert_data = []
        for weather_item in weather_data_list:
            data_tuple = (
                weather_item.get("district_name", ""),
                weather_item.get("date", ""),
                weather_item.get("weather_status", ""),
                weather_item.get("max_temp", None),
                weather_item.get("min_temp", None),
                weather_item.get("wind", ""),
            )
            insert_data.append(data_tuple)

        # 批量插入数据
        cursor.executemany(insert_sql, insert_data)
        conn.commit()

        # 打印插入结果（日志记录）
        inserted_count = cursor.rowcount
        logger.info(f"成功插入{inserted_count}条新天气数据")

        # 插入完成后查询当前记录数
        cursor.execute(f"SELECT COUNT(*) FROM {WEATHER_TABLE_NAME}")
        after_count = cursor.fetchone()[0]
        logger.info(f"更新后数据表{WEATHER_TABLE_NAME}记录数: {after_count}")

        return True

    except Exception as e:
        logger.error(f"插入天气数据失败:{str(e)}", exc_info=True)
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            conn.close()
            logger.info("数据库连接已关闭")


def get_last_update_time():
    """
    获取数据库的最后更新时间
    :return: 最后更新时间字符串，失败返回None
    """
    conn = None
    try:
        conn = get_db_connection()
        if not conn:
            logger.error("无法获取数据库连接，无法查询最后更新时间")
            return None

        cursor = conn.cursor()
        # 查询最后一条记录的创建时间
        cursor.execute(
            f"SELECT create_time FROM {WEATHER_TABLE_NAME} ORDER BY create_time DESC LIMIT 1"
        )
        result = cursor.fetchone()

        if result:
            return result[0]
        return None
    except Exception as e:
        logger.error(f"查询最后更新时间失败：{str(e)}", exc_info=True)
        return None
    finally:
        if conn:
            conn.close()
            logger.info("数据库连接已关闭")


def query_weather_data(input_name=None, limit=7):
    """
    查询天气数据（用于验证存储结果）
    :param input_name:目标区县名称（None则查询所有区县）
    :param limit: 返回结果条数
    :return:天气数据列表，失败返回None
    """
    conn = None
    try:
        conn = get_db_connection()
        if not conn:
            logger.error("无法获取数据库连接，无法查询天气数据")
            return None

        cursor = conn.cursor()

        # 构建查询SQL
        query_sql = f"SELECT * FROM {WEATHER_TABLE_NAME}"
        params = []
        if input_name:
            query_sql += " WHERE district_name = ?"
            params.append(input_name)
        query_sql += " ORDER BY date DESC LIMIT ?"
        params.append(limit)

        # 执行查询
        cursor.execute(query_sql, params)
        results = cursor.fetchall()

        # 转换为字典列表（方便查看）
        weather_list = []
        for row in results:
            weather_dict = dict(row)
            weather_list.append(weather_dict)

        logger.info(f"成功查询到{len(weather_list)}条天气数据")
        return weather_list
    except Exception as e:
        logger.error(f"查询天气数据失败：{str(e)}", exc_info=True)
        return None
    finally:
        if conn:
            conn.close()
            logger.info("数据库连接已关闭")
