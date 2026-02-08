import matplotlib.pyplot as plt
import pandas as pd
from core.db_operate import get_db_connection

# 配置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei"]  # 中文字体设置为黑体
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题


def plot_weather_data(district_name):
    """
    绘制区县天气数据的折线图
    :param district_name:区县名称
    """
    # 从数据库中查询区县天气数据
    query = (
        "SELECT date, max_temp, min_temp FROM city_7d_weather WHERE district_name = ?"
    )
    conn = get_db_connection()
    df = pd.read_sql_query(query, conn, params=[district_name])
    conn.close()

    # 绘制折线图
    plt.figure(figsize=(10, 6))
    plt.plot(
        df["date"],
        df["max_temp"],
        marker="o",
        linestyle="-",
        color="r",
        label="最高温度",
    )
    plt.plot(
        df["date"],
        df["min_temp"],
        marker="o",
        linestyle="-",
        color="b",
        label="最低温度",
    )
    plt.title(f"{district_name} 天气数据")
    plt.xlabel("日期")
    plt.ylabel("温度 (℃)")
    # 设置固定的温度范围，比如 -20°C 到 40°C
    plt.ylim(-20, 40)
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()
